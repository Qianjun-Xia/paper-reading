#!/usr/bin/env python3
"""Companion server for per-section chat in the rendered paper notes.

Serves the `site/` HTML and answers in-note questions by shelling out to the
Claude Code CLI in headless mode (`claude -p`). It deliberately unsets
ANTHROPIC_API_KEY for the subprocess so the CLI uses the claude.ai / Max login
(no separate API billing), and runs the CLI in a neutral temp cwd so the repo's
own CLAUDE.md / skills do not leak into the answer.

Chat is grounded in the paper: for a note `<slug>.md`, the server loads the note
and, if present, the full paper text `notes/**/<slug>.paper.txt`. Each exchange
is persisted to `<slug>.chat.json` (git-trackable) and re-embedded into
`site/<slug>.html` so the history travels with the file.

Usage:
    python3 .claude/skills/paper-deep-reading/scripts/serve.py [--port 8765] \
        [--notes notes] [--site site] [--model sonnet]
Then open the printed http://localhost:<port>/ URL.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
import threading
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.getcwd()
ARGS = None
_LOCK = threading.Lock()

SYS_PROMPT = (
    "你是一个论文精读助手。用户正在阅读一篇论文的中文精读笔记，就地针对其中"
    "某个部分提问。请严格基于提供的【论文全文】和【笔记】内容回答，聚焦用户"
    "【当前所在部分】。要求：\n"
    "- 只依据给定材料，找不到依据就明确说“论文/笔记中未提及/不确定”，绝不编造"
    "数据、结论或引用。\n"
    "- 区分“论文事实”与“你的推断”；给判断时标注这是分析。\n"
    "- 用中文，简洁准确，可追溯到论文事实（必要时点名具体表/图/公式）。\n"
    "- 只输出回答正文，不要使用任何工具、不要读写文件、不要输出无关内容。"
)


def find_note(slug):
    """Return (note_md_text, paper_text_or_None) for a slug."""
    note_md, paper_txt = None, None
    for root, _, files in os.walk(ARGS.notes):
        for f in files:
            if f == slug + ".md":
                note_md = open(os.path.join(root, f), encoding="utf-8").read()
            elif f == slug + ".paper.txt":
                paper_txt = open(os.path.join(root, f), encoding="utf-8").read()
    return note_md, paper_txt


def build_prompt(note_md, paper_txt, section, section_text, history, question,
                 quote=""):
    parts = []
    parts.append("【论文全文】")
    parts.append(paper_txt.strip() if paper_txt else "（未提供论文全文，仅依据下方笔记回答；如需论文细节而笔记未覆盖，请说明不确定。）")
    parts.append("\n【笔记全文】\n" + (note_md or "（无）").strip())
    parts.append("\n【用户当前所在部分】：" + section)
    if section_text:
        parts.append(section_text.strip())
    if quote:
        parts.append("\n【用户特别选中并针对这段发问，回答请紧扣它】：\n“" + quote.strip() + "”")
    if history:
        parts.append("\n【本部分对话历史】")
        for turn in history:
            role = "用户" if turn.get("role") == "user" else "助手"
            parts.append("%s：%s" % (role, turn.get("content", "").strip()))
    parts.append("\n【用户问题】\n" + question.strip())
    return "\n".join(parts)


def ask_claude(prompt, model):
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)  # force claude.ai / Max login
    env.pop("ANTHROPIC_AUTH_TOKEN", None)
    cmd = ["claude", "-p", "--model", model,
           "--append-system-prompt", SYS_PROMPT,
           "--no-session-persistence"]
    with tempfile.TemporaryDirectory() as neutral_cwd:
        proc = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True,
            env=env, cwd=neutral_cwd, timeout=180)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or "claude CLI failed").strip()[:500])
    return proc.stdout.strip()


def note_dir(slug):
    """Directory containing <slug>.md, or None."""
    for root, _, files in os.walk(ARGS.notes):
        if slug + ".md" in files:
            return root
    return None


def find_pdf(slug):
    """Path to the paper PDF sidecar <slug>.pdf next to the note, or None."""
    d = note_dir(slug)
    if d:
        p = os.path.join(d, slug + ".pdf")
        if os.path.exists(p):
            return p
    return None


def normalize(o):
    """Coerce any stored chat blob to the {sections, highlights, reader} schema."""
    if not isinstance(o, dict):
        return {}
    if "sections" in o or "highlights" in o or "reader" in o:
        return o
    return {"sections": o}  # legacy flat {heading: [msgs]}


def load_chatdata(slug):
    d = note_dir(slug)
    if not d:
        return {}
    p = os.path.join(d, slug + ".chat.json")
    if not os.path.exists(p):
        return {}
    try:
        return normalize(json.load(open(p, encoding="utf-8")))
    except Exception:
        return {}


def save_chat(slug, chats):
    """Merge chats into <slug>.chat.json (per top-level key) and re-embed."""
    with _LOCK:
        d = note_dir(slug)
        if d is None:
            raise RuntimeError("note not found: %s" % slug)
        merged = load_chatdata(slug)
        for k, v in normalize(chats).items():
            merged[k] = v  # posted keys are authoritative (sections/highlights/reader)
        with open(os.path.join(d, slug + ".chat.json"), "w", encoding="utf-8") as fh:
            json.dump(merged, fh, ensure_ascii=False, indent=2)
        # re-embed into the note html so history travels with the file
        html_path = os.path.join(ARGS.site, slug + ".html")
        if os.path.exists(html_path):
            html = open(html_path, encoding="utf-8").read()
            blob = json.dumps(merged, ensure_ascii=False).replace("</", "<\\/")
            new = re.sub(
                r'(<script id="chat-data" type="application/json">)(.*?)(</script>)',
                lambda m: m.group(1) + blob + m.group(3),
                html, count=1, flags=re.DOTALL)
            open(html_path, "w", encoding="utf-8").write(new)
        return merged


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ARGS.site, **k)

    def log_message(self, *a):  # quieter
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _qs(self):
        q = urllib.parse.urlparse(self.path).query
        return {k: v[0] for k, v in urllib.parse.parse_qs(q).items()}

    def do_GET(self):
        if self.path.startswith("/api/health"):
            return self._json(200, {"ok": True, "model": ARGS.model})
        if self.path.startswith("/api/chatdata"):
            slug = self._qs().get("slug", "")
            return self._json(200, load_chatdata(slug))
        if self.path.startswith("/api/pdf"):
            slug = self._qs().get("slug", "")
            path = find_pdf(slug)
            if not path:
                return self._json(404, {"error": "pdf not found for %s" % slug})
            data = open(path, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return self._json(400, {"error": "bad json"})

        if self.path.startswith("/api/chat"):
            slug = data.get("slug", "")
            note_md, paper_txt = find_note(slug)
            if note_md is None:
                return self._json(404, {"error": "note not found: %s" % slug})
            prompt = build_prompt(
                note_md, paper_txt, data.get("section", ""),
                data.get("section_text", ""), data.get("history", []),
                data.get("question", ""), data.get("quote", ""))
            model = data.get("model") or ARGS.model
            try:
                answer = ask_claude(prompt, model)
            except subprocess.TimeoutExpired:
                return self._json(504, {"error": "claude 超时（>180s）"})
            except Exception as e:
                return self._json(500, {"error": str(e)})
            return self._json(200, {"answer": answer, "model": model})

        if self.path.startswith("/api/save"):
            try:
                save_chat(data.get("slug", ""), data.get("chats", {}))
            except Exception as e:
                return self._json(500, {"error": str(e)})
            return self._json(200, {"ok": True})

        return self._json(404, {"error": "unknown endpoint"})


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--notes", default="notes")
    ap.add_argument("--site", default="site")
    ap.add_argument("--model", default="sonnet",
                    help="default model for chat (sonnet/opus/haiku)")
    ARGS = ap.parse_args()

    ARGS.notes = os.path.abspath(ARGS.notes)
    ARGS.site = os.path.abspath(ARGS.site)
    srv = ThreadingHTTPServer(("127.0.0.1", ARGS.port), Handler)
    url = "http://localhost:%d/" % ARGS.port
    print("Paper-notes chat server (backend: claude -p via Max login)")
    print("  notes: %s" % ARGS.notes)
    print("  site : %s" % ARGS.site)
    print("  model: %s (override per-message in the UI)" % ARGS.model)
    print("Open %s and click 💬 on any section." % url)
    print("Ctrl-C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()
