#!/usr/bin/env python3
"""Render paper-reading Markdown notes into styled, self-contained HTML.

Markdown stays the source of truth; this produces the human-facing HTML:
- per-note page: metadata card, tag pills, collapsible sections, KaTeX math,
  code highlighting, TOC sidebar, reading-progress bar, light/dark theme.
- index.html: searchable / filterable overview of all notes.

Pure standard library. Rendering libs (marked / KaTeX / highlight.js) load from
CDN at view time, so viewing needs internet but files stay small and shareable.

Usage:
    python3 build_html.py [--notes notes] [--out site]
"""
import argparse
import html
import json
import os
import re
import sys

# Sections opened by default; everything else starts collapsed.
OPEN_SECTIONS = {"TL;DR", "毒舌评论", "Motivation and Basic Idea", "Method"}
# Sections rendered as a special callout instead of a plain section.
SPICY_SECTIONS = {"毒舌评论"}
LINK_KEYS = {"Paper", "Code", "Dataset / Artifact"}


def parse_note(path):
    """Parse one note .md into {title, meta, sections, tldr}."""
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()

    title = os.path.basename(path)[:-3]
    sections = []  # list of (heading, body_lines)
    cur_heading, cur_body = None, []

    for line in lines:
        if line.startswith("# ") and title == os.path.basename(path)[:-3]:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            if cur_heading is not None:
                sections.append((cur_heading, "\n".join(cur_body).strip()))
            cur_heading, cur_body = line[3:].strip(), []
        elif cur_heading is not None:
            cur_body.append(line)
    if cur_heading is not None:
        sections.append((cur_heading, "\n".join(cur_body).strip()))

    meta = {}
    for heading, body in sections:
        if heading == "Metadata":
            for ln in body.splitlines():
                m = re.match(r"-\s*([^:]+):\s*(.*)$", ln.strip())
                if m:
                    meta[m.group(1).strip()] = m.group(2).strip()
            break

    tldr = ""
    for heading, body in sections:
        if heading == "TL;DR":
            tldr = re.sub(r"\s+", " ", body).strip()[:160]
            break

    return {"title": title, "meta": meta, "sections": sections, "tldr": tldr}


def split_tags(value):
    parts = re.split(r"[,，、]", value)
    tags = []
    for p in parts:
        p = p.strip().strip("`").strip()
        if p and p.upper() not in {"N/A", "TBD", "UNKNOWN"}:
            tags.append(p)
    return tags


def anchor_id(i):
    return "sec-%d" % i


def render_meta_card(meta):
    rows = []
    tags = split_tags(meta.get("Tags", ""))
    status = meta.get("Status", "").strip() or "TODO"

    for key, val in meta.items():
        if not val or key in {"Tags", "Status", "Title", "Note Name"}:
            continue
        if key in LINK_KEYS and re.match(r"https?://", val):
            cell = '<a class="link-btn" href="%s" target="_blank" rel="noopener">%s ↗</a>' % (
                html.escape(val), html.escape(key))
        else:
            cell = html.escape(val)
        rows.append('<div class="meta-row"><span class="meta-k">%s</span>'
                    '<span class="meta-v">%s</span></div>' % (html.escape(key), cell))

    tag_html = "".join('<span class="pill">%s</span>' % html.escape(t) for t in tags)
    status_cls = "done" if status.upper() == "DONE" else "todo"
    return (
        '<div class="meta-card">'
        '<div class="meta-top">'
        '<span class="status %s">%s</span>'
        '<div class="tags">%s</div>'
        '</div>'
        '<div class="meta-grid">%s</div>'
        '</div>'
    ) % (status_cls, html.escape(status), tag_html, "".join(rows))


def render_note_html(note, page_tpl, slug, chat_data):
    title = note["title"]
    toc, body = [], []
    idx = 0
    for heading, sec_body in note["sections"]:
        if heading == "Metadata":
            continue
        idx += 1
        aid = anchor_id(idx)
        toc.append('<a href="#%s">%s</a>' % (aid, html.escape(heading)))
        is_open = "open" if heading in OPEN_SECTIONS else ""
        cls = "section spicy" if heading in SPICY_SECTIONS else "section"
        h_attr = html.escape(heading, quote=True)
        body.append(
            '<details class="%s" id="%s" %s data-section="%s">'
            '<summary>%s'
            '<button class="chat-toggle" type="button" title="就这段提问">💬<span class="chat-badge"></span></button>'
            '</summary>'
            '<div class="md"><textarea hidden>%s</textarea></div>'
            '<div class="chat" hidden>'
            '<div class="chat-log"></div>'
            '<div class="chat-input">'
            '<textarea class="chat-q" rows="2" placeholder="就这一部分向 Claude 提问，回答基于论文全文与本笔记…"></textarea>'
            '<button class="chat-send" type="button">发送</button>'
            '</div></div>'
            '</details>' % (cls, aid, is_open, h_attr, html.escape(heading),
                            html.escape(sec_body))
        )

    chat_blob = json.dumps(chat_data, ensure_ascii=False).replace("</", "<\\/")
    return (page_tpl
            .replace("@@TITLE@@", html.escape(title))
            .replace("@@META_CARD@@", render_meta_card(note["meta"]))
            .replace("@@TOC@@", "".join(toc))
            .replace("@@SECTIONS@@", "".join(body))
            .replace("@@READER_HREF@@", html.escape(slug + ".reader.html", quote=True))
            .replace("@@SLUG@@", json.dumps(slug).replace("</", "<\\/"))
            .replace("@@CHATDATA@@", chat_blob))


def render_index_html(cards, index_tpl):
    data = json.dumps(cards, ensure_ascii=False)
    all_tags = sorted({t for c in cards for t in c["tags"]})
    chips = "".join('<button class="chip" data-tag="%s">%s</button>'
                    % (html.escape(t), html.escape(t)) for t in all_tags)
    return (index_tpl
            .replace("@@COUNT@@", str(len(cards)))
            .replace("@@CHIPS@@", chips)
            .replace("@@DATA@@", data))


# ---------------------------------------------------------------------------
# Templates (CDN-backed; math/code render client-side).
# ---------------------------------------------------------------------------

CDN = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
"""

BASE_CSS = """
:root{
  --bg:#f7f7f8; --panel:#ffffff; --ink:#1a1a1f; --muted:#6a6a76;
  --line:#e6e6ea; --accent:#4f46e5; --accent-soft:#eef0ff;
  --spice:#e0453a; --spice-bg:#fff2f0; --spice-line:#f4b8b2;
  --pill:#eef0ff; --pill-ink:#4338ca; --done:#0f9d58; --todo:#b58100;
  --shadow:0 1px 3px rgba(0,0,0,.06),0 8px 24px rgba(0,0,0,.05);
}
@media (prefers-color-scheme:dark){:root{
  --bg:#0e0e12; --panel:#17171d; --ink:#e9e9ef; --muted:#9a9aa8;
  --line:#26262f; --accent:#8b83ff; --accent-soft:#1e1c33;
  --spice:#ff7a70; --spice-bg:#2a1614; --spice-line:#5c2a26;
  --pill:#221f3a; --pill-ink:#b9b2ff; --done:#3ddc84; --todo:#e0b64d;
  --shadow:0 1px 3px rgba(0,0,0,.4),0 10px 30px rgba(0,0,0,.35);
}}
[data-theme=light]{color-scheme:light;--bg:#f7f7f8;--panel:#fff;--ink:#1a1a1f;--muted:#6a6a76;--line:#e6e6ea;--accent:#4f46e5;--accent-soft:#eef0ff;--spice:#e0453a;--spice-bg:#fff2f0;--spice-line:#f4b8b2;--pill:#eef0ff;--pill-ink:#4338ca;--done:#0f9d58;--todo:#b58100;}
[data-theme=dark]{color-scheme:dark;--bg:#0e0e12;--panel:#17171d;--ink:#e9e9ef;--muted:#9a9aa8;--line:#26262f;--accent:#8b83ff;--accent-soft:#1e1c33;--spice:#ff7a70;--spice-bg:#2a1614;--spice-line:#5c2a26;--pill:#221f3a;--pill-ink:#b9b2ff;--done:#3ddc84;--todo:#e0b64d;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font:16px/1.7 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  -webkit-font-smoothing:antialiased;}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.progress{position:fixed;top:0;left:0;height:3px;width:0;background:var(--accent);z-index:50;transition:width .1s}
.topbar{position:sticky;top:0;z-index:40;display:flex;align-items:center;gap:12px;
  padding:12px 20px;background:color-mix(in srgb,var(--panel) 88%,transparent);
  backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar .home{font-weight:600}
.spacer{flex:1}
.theme-btn{border:1px solid var(--line);background:var(--panel);color:var(--ink);
  border-radius:8px;padding:6px 10px;cursor:pointer;font-size:14px}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 80px;
  display:grid;grid-template-columns:220px 1fr;gap:36px}
.toc{position:sticky;top:76px;align-self:start;max-height:calc(100vh-100px);overflow:auto;
  font-size:14px;border-left:2px solid var(--line);padding-left:14px}
.toc a{display:block;color:var(--muted);padding:3px 0}
.toc a:hover,.toc a.active{color:var(--accent);text-decoration:none}
.content{min-width:0}
h1.title{font-size:28px;line-height:1.35;margin:0 0 18px}
.meta-card{background:var(--panel);border:1px solid var(--line);border-radius:14px;
  padding:16px 18px;margin-bottom:22px;box-shadow:var(--shadow)}
.meta-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.tags{display:flex;gap:6px;flex-wrap:wrap}
.pill{background:var(--pill);color:var(--pill-ink);border-radius:999px;
  padding:3px 10px;font-size:12.5px;font-weight:500}
.status{border-radius:999px;padding:3px 12px;font-size:12.5px;font-weight:600}
.status.done{background:color-mix(in srgb,var(--done) 18%,transparent);color:var(--done)}
.status.todo{background:color-mix(in srgb,var(--todo) 18%,transparent);color:var(--todo)}
.meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:6px 22px}
.meta-row{display:flex;gap:10px;font-size:14px;padding:3px 0;border-top:1px dashed var(--line)}
.meta-k{color:var(--muted);min-width:120px}
.meta-v{color:var(--ink);word-break:break-word}
.link-btn{background:var(--accent-soft);border-radius:7px;padding:2px 9px;font-size:13px}
details.section{background:var(--panel);border:1px solid var(--line);border-radius:12px;
  margin:12px 0;box-shadow:var(--shadow);overflow:hidden}
details.section>summary{cursor:pointer;list-style:none;padding:14px 18px;font-weight:600;
  font-size:16.5px;display:flex;align-items:center;gap:10px;user-select:none}
details.section>summary::-webkit-details-marker{display:none}
details.section>summary::before{content:"▸";color:var(--accent);font-size:12px;transition:transform .15s}
details.section[open]>summary::before{transform:rotate(90deg)}
details.section .md{padding:2px 18px 16px}
details.spicy{border-color:var(--spice-line);background:var(--spice-bg)}
details.spicy>summary{color:var(--spice)}
details.spicy>summary::before{content:"🌶";color:var(--spice)}
.md p{margin:.6em 0}
.md ul,.md ol{padding-left:1.4em}
.md li{margin:.25em 0}
.md table{border-collapse:collapse;width:100%;margin:1em 0;font-size:14.5px;display:block;overflow:auto}
.md th,.md td{border:1px solid var(--line);padding:7px 11px;text-align:left}
.md th{background:var(--accent-soft)}
.md code{background:var(--pill);color:var(--pill-ink);border-radius:5px;padding:1px 6px;font-size:.9em}
.md pre{margin:1em 0;border-radius:10px;overflow:auto}
.md pre code{display:block;background:#282c34;color:#abb2bf;padding:14px 16px;border-radius:10px;font-size:13.5px}
.md blockquote{border-left:3px solid var(--accent);margin:1em 0;padding:.2em 1em;color:var(--muted)}
.md img{max-width:100%;border-radius:10px;border:1px solid var(--line)}
.md h3,.md h4{margin:1.1em 0 .4em}
.katex-display{overflow:auto hidden;padding:2px 0}
@media(max-width:820px){.wrap{grid-template-columns:1fr}.toc{display:none}}
"""

RENDER_JS = r"""
function renderMarkdown(src){
  var math=[];
  src=src.replace(/\$\$([\s\S]+?)\$\$/g,function(_,x){math.push([x,true]);return "\u0091MJX"+(math.length-1)+"\u0092";});
  src=src.replace(/\$([^\$\n]+?)\$/g,function(_,x){math.push([x,false]);return "\u0091MJX"+(math.length-1)+"\u0092";});
  var out=marked.parse(src);
  out=out.replace(/\u0091MJX(\d+)\u0092/g,function(m,i){
    var t=math[i][0],d=math[i][1];
    try{return katex.renderToString(t,{displayMode:d,throwOnError:false});}catch(e){return m;}
  });
  return out;
}
function renderAll(){
  marked.setOptions({gfm:true,breaks:false});
  document.querySelectorAll(".md").forEach(function(el){
    var ta=el.querySelector("textarea");
    if(!ta)return;
    el.innerHTML=renderMarkdown(ta.value);
    if(window.hljs)el.querySelectorAll("pre code").forEach(function(b){hljs.highlightElement(b);});
  });
}
function initTheme(){
  var saved=localStorage.getItem("pr-theme");
  if(saved)document.documentElement.setAttribute("data-theme",saved);
  var btn=document.getElementById("themeBtn");
  if(btn)btn.onclick=function(){
    var cur=document.documentElement.getAttribute("data-theme");
    var next=cur==="dark"?"light":(cur==="light"?"dark":
      (matchMedia("(prefers-color-scheme:dark)").matches?"light":"dark"));
    document.documentElement.setAttribute("data-theme",next);
    localStorage.setItem("pr-theme",next);
  };
}
function initProgress(){
  var bar=document.querySelector(".progress");if(!bar)return;
  addEventListener("scroll",function(){
    var h=document.documentElement,max=h.scrollHeight-h.clientHeight;
    bar.style.width=(max>0?(h.scrollTop/max*100):0)+"%";
  });
}
function initToc(){
  var links=[].slice.call(document.querySelectorAll(".toc a"));
  if(!links.length)return;
  addEventListener("scroll",function(){
    var best=null,bt=-1e9;
    links.forEach(function(a){
      var el=document.querySelector(a.getAttribute("href"));if(!el)return;
      var top=el.getBoundingClientRect().top;
      if(top<120&&top>bt){bt=top;best=a;}
    });
    links.forEach(function(a){a.classList.toggle("active",a===best);});
  });
}
window.renderMarkdown=renderMarkdown;
function boot(){renderAll();initTheme();initProgress();initToc();}
if(document.readyState!=="loading")setTimeout(boot,60);else addEventListener("DOMContentLoaded",function(){setTimeout(boot,60);});
"""

CHAT_CSS = """
.chat-toggle{margin-left:auto;border:none;background:transparent;cursor:pointer;
  font-size:15px;opacity:.55;position:relative;padding:2px 4px}
.chat-toggle:hover{opacity:1}
details[open]>summary .chat-toggle.active{opacity:1}
.chat-badge{position:absolute;top:-3px;right:-6px;min-width:15px;height:15px;
  background:var(--accent);color:#fff;border-radius:8px;font-size:10px;line-height:15px;
  padding:0 4px;display:none}
.chat-badge.show{display:inline-block}
.chat{border-top:1px dashed var(--line);margin:2px 18px 14px;padding-top:10px}
.chat[hidden]{display:none}
.chat-log{display:flex;flex-direction:column;gap:10px;margin-bottom:10px}
.msg{max-width:88%;padding:9px 12px;border-radius:12px;font-size:14.5px;line-height:1.6;white-space:pre-wrap;word-break:break-word}
.msg.user{align-self:flex-end;background:var(--accent);color:#fff;border-bottom-right-radius:4px}
.msg.bot{align-self:flex-start;background:var(--pill);color:var(--ink);border-bottom-left-radius:4px}
.msg.bot .katex{color:var(--ink)}
.msg.err{align-self:flex-start;background:var(--spice-bg);color:var(--spice);border:1px solid var(--spice-line)}
.msg.pending{opacity:.6;font-style:italic}
.msg.bot pre{background:#282c34;color:#abb2bf;padding:10px 12px;border-radius:8px;overflow:auto;font-size:13px}
.msg.bot code{background:rgba(127,127,127,.18);border-radius:4px;padding:1px 5px}
.chat-input{display:flex;gap:8px;align-items:flex-end}
.chat-q{flex:1;resize:vertical;min-height:40px;padding:8px 10px;border:1px solid var(--line);
  border-radius:9px;background:var(--panel);color:var(--ink);font:14px/1.5 inherit}
.chat-send{border:none;background:var(--accent);color:#fff;border-radius:9px;
  padding:9px 16px;cursor:pointer;font-size:14px;white-space:nowrap}
.chat-send:disabled{opacity:.5;cursor:not-allowed}
.srv{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--muted);
  border:1px solid var(--line);border-radius:999px;padding:4px 10px}
.srv .dot{width:8px;height:8px;border-radius:50%;background:var(--todo)}
.srv.up .dot{background:var(--done)}
.srv.down .dot{background:var(--spice)}
.model-sel{border:1px solid var(--line);background:var(--panel);color:var(--ink);
  border-radius:8px;padding:5px 8px;font-size:13px}
/* selection-to-ask highlights + anchored threads */
mark.hl{background:color-mix(in srgb,var(--accent) 22%,transparent);color:inherit;
  border-radius:3px;padding:0 1px;cursor:pointer;
  box-decoration-break:clone;-webkit-box-decoration-break:clone}
mark.hl:hover{background:color-mix(in srgb,var(--accent) 34%,transparent)}
mark.hl.active{background:color-mix(in srgb,var(--accent) 44%,transparent);
  box-shadow:0 0 0 1px var(--accent)}
.hl-ask{position:absolute;z-index:60;border:none;background:var(--accent);color:#fff;
  border-radius:8px;padding:6px 12px;font-size:13px;cursor:pointer;box-shadow:var(--shadow)}
.hl-ask[hidden]{display:none}
.hl-panel{position:absolute;z-index:55;width:440px;height:440px;
  min-width:300px;min-height:240px;max-width:calc(100vw - 24px);
  resize:both;overflow:hidden;display:flex;flex-direction:column;
  background:var(--panel);border:1px solid var(--line);border-radius:12px;
  box-shadow:var(--shadow);padding:12px}
.hl-head{display:flex;gap:8px;align-items:flex-start;margin-bottom:9px;flex:0 0 auto}
.hl-quote{flex:1;font-size:12.5px;color:var(--muted);font-style:italic;
  border-left:3px solid var(--accent);padding-left:8px;line-height:1.5;
  max-height:64px;overflow:auto}
.hl-actions{display:flex;gap:2px}
.hl-actions button{border:none;background:transparent;cursor:pointer;font-size:14px;opacity:.55;padding:2px 3px}
.hl-actions button:hover{opacity:1}
.hl-drag{cursor:move;user-select:none}
.hl-log{flex:1 1 auto;display:flex;flex-direction:column;gap:9px;
  min-height:60px;overflow:auto;margin-bottom:9px}
.hl-panel .chat-input{flex:0 0 auto}
.pr-toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);z-index:70;
  background:var(--ink);color:var(--bg);padding:8px 14px;border-radius:8px;font-size:13px;box-shadow:var(--shadow)}
"""

CHAT_JS = r"""
(function(){
  var SLUG=@@SLUG@@;
  var EMBED={}; try{EMBED=JSON.parse(document.getElementById("chat-data").textContent||"{}");}catch(e){}
  var LS="pr-chat:"+SLUG;
  function migrate(o){o=o||{};
    if(o.sections===undefined&&o.highlights===undefined)return {sections:o||{},highlights:[]};
    return {sections:o.sections||{},highlights:o.highlights||[]};}
  var state=migrate(EMBED);
  try{var ls=JSON.parse(localStorage.getItem(LS)||"null"); if(ls)state=migrate(ls);}catch(e){}
  var srvUp=false, model="sonnet", hlSeq=0;
  state.highlights.forEach(function(h){var m=/^h(\d+)$/.exec(h.id||"");if(m)hlSeq=Math.max(hlSeq,+m[1]);if(!h.thread)h.thread=[];});

  function cssEsc(s){return String(s).replace(/["\\]/g,"\\$&");}
  function renderBot(el,text){
    if(window.renderMarkdown){try{el.innerHTML=window.renderMarkdown(text);
      if(window.hljs)el.querySelectorAll("pre code").forEach(function(b){hljs.highlightElement(b);});
      return;}catch(e){}}
    el.textContent=text;
  }
  function renderMsgs(container,thread){
    container.innerHTML="";
    (thread||[]).forEach(function(m){
      var d=document.createElement("div");
      d.className="msg "+(m.role==="user"?"user":(m.role==="error"?"err":"bot"));
      if(m.role==="user")d.textContent=m.content; else renderBot(d,m.content);
      container.appendChild(d);
    });
    container.scrollTop=container.scrollHeight;
  }
  function saveLocal(){try{localStorage.setItem(LS,JSON.stringify(state));}catch(e){}}
  function saveServer(){ if(srvUp)fetch("/api/save",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({slug:SLUG,chats:state})}).catch(function(){}); }
  function saveAll(){saveLocal();saveServer();}
  function askServer(payload){
    return fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(Object.assign({slug:SLUG,model:model},payload))})
      .then(function(r){return r.json().then(function(j){return {ok:r.ok,j:j};});});
  }
  function needServer(){alert("本地服务未连接。请先运行：\nbash .claude/skills/paper-deep-reading/scripts/chat.sh\n然后从打开的 http://localhost 地址访问本页。");}
  function sectionEl(sec){return document.querySelector('details[data-section="'+cssEsc(sec)+'"]');}
  function sectionText(d){var ta=d&&d.querySelector(".md textarea");return ta?ta.value:"";}

  /* ---------- per-section chat ---------- */
  function badge(d){var sec=d.getAttribute("data-section");var b=d.querySelector(".chat-badge");
    var n=(state.sections[sec]||[]).filter(function(m){return m.role==="user";}).length;
    if(n){b.textContent=n;b.classList.add("show");}else b.classList.remove("show");}
  function sendSection(d){
    var sec=d.getAttribute("data-section"),q=d.querySelector(".chat-q"),btn=d.querySelector(".chat-send"),log=d.querySelector(".chat-log");
    var text=q.value.trim(); if(!text)return; if(!srvUp){needServer();return;}
    state.sections[sec]=state.sections[sec]||[]; state.sections[sec].push({role:"user",content:text});
    q.value=""; renderMsgs(log,state.sections[sec]); badge(d); saveLocal();
    var pend=document.createElement("div");pend.className="msg bot pending";pend.textContent="Claude 思考中…";log.appendChild(pend);log.scrollTop=log.scrollHeight;btn.disabled=true;
    askServer({section:sec,section_text:sectionText(d),history:state.sections[sec].slice(0,-1),question:text})
    .then(function(res){ if(res.ok&&res.j.answer)state.sections[sec].push({role:"bot",content:res.j.answer});
      else state.sections[sec].push({role:"error",content:"出错："+(res.j.error||"未知错误")});
      renderMsgs(log,state.sections[sec]);badge(d);saveAll();btn.disabled=false; })
    .catch(function(e){ state.sections[sec].push({role:"error",content:"请求失败："+e}); renderMsgs(log,state.sections[sec]);saveLocal();btn.disabled=false; });
  }
  function initSections(){
    document.querySelectorAll("details[data-section]").forEach(function(d){
      var panel=d.querySelector(".chat"),log=d.querySelector(".chat-log"),toggle=d.querySelector(".chat-toggle"),q=d.querySelector(".chat-q"),btn=d.querySelector(".chat-send");
      renderMsgs(log,state.sections[d.getAttribute("data-section")]); badge(d);
      toggle.onclick=function(ev){ev.preventDefault();ev.stopPropagation();
        if(!d.open)d.open=true; panel.hidden=!panel.hidden; toggle.classList.toggle("active",!panel.hidden); if(!panel.hidden)q.focus();};
      btn.onclick=function(){sendSection(d);};
      q.addEventListener("keydown",function(e){if((e.metaKey||e.ctrlKey)&&e.key==="Enter"){e.preventDefault();sendSection(d);}});
    });
  }

  /* ---------- highlight anchoring ---------- */
  function skip(node){return node.parentElement&&node.parentElement.closest(".katex, pre, .chat, .hl-panel");}
  function fullMap(md){
    var full="",map=[],w=document.createTreeWalker(md,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
      return (n.nodeValue&&!skip(n))?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT;}});
    var n; while(n=w.nextNode()){map.push({node:n,start:full.length,len:n.nodeValue.length});full+=n.nodeValue;}
    return {full:full,map:map};
  }
  function loc(map,pos){for(var i=0;i<map.length;i++){var m=map[i];if(pos<=m.start+m.len)return{node:m.node,offset:Math.max(0,pos-m.start)};}
    var last=map[map.length-1];return{node:last.node,offset:last.len};}
  function buildRange(md,a,b){var fm=fullMap(md);if(!fm.map.length)return null;var s=loc(fm.map,a),e=loc(fm.map,b);var r=document.createRange();r.setStart(s.node,s.offset);r.setEnd(e.node,e.offset);return r;}
  function wrapRange(range,id){
    var root=range.commonAncestorContainer;if(root.nodeType===3)root=root.parentNode;
    var nodes=[],w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
      return (range.intersectsNode(n)&&n.nodeValue&&!skip(n))?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT;}});
    var n; while(n=w.nextNode())nodes.push(n);
    if(!nodes.length&&range.startContainer.nodeType===3)nodes=[range.startContainer];
    nodes.forEach(function(node){
      var s=(node===range.startContainer)?range.startOffset:0;
      var e=(node===range.endContainer)?range.endOffset:node.nodeValue.length;
      if(e<=s)return;
      var r=document.createRange();r.setStart(node,s);r.setEnd(node,e);
      var mk=document.createElement("mark");mk.className="hl";mk.dataset.hlId=id;
      try{r.surroundContents(mk);}catch(err){}
    });
  }
  function marksOf(id){return Array.prototype.slice.call(document.querySelectorAll('mark.hl[data-hl-id="'+cssEsc(id)+'"]'));}
  function bindMarks(hl){marksOf(hl.id).forEach(function(mk){mk.onclick=function(ev){ev.stopPropagation();openPanel(hl,mk);};});}
  function locateAndWrap(hl){
    var d=sectionEl(hl.section); if(!d)return false;
    var md=d.querySelector(".md"),fm=fullMap(md); if(!fm.full)return false;
    var idx=-1;
    if(hl.before||hl.after){var probe=(hl.before||"")+hl.quote+(hl.after||"");var p=fm.full.indexOf(probe);if(p>=0)idx=p+(hl.before||"").length;}
    if(idx<0)idx=fm.full.indexOf(hl.quote);
    if(idx<0)return false;
    var r=buildRange(md,idx,idx+hl.quote.length); if(!r)return false;
    wrapRange(r,hl.id); bindMarks(hl); return true;
  }
  function reapplyAll(){state.highlights.slice().forEach(function(hl){locateAndWrap(hl);});}

  /* ---------- anchored thread panel ---------- */
  var openCard=null;
  function closeCard(){if(openCard){openCard.remove();openCard=null;}
    document.querySelectorAll("mark.hl.active").forEach(function(m){m.classList.remove("active");});}
  function place(card,anchor){var r=anchor.getBoundingClientRect();
    card.style.top=(r.bottom+window.scrollY+6)+"px";
    var maxL=window.scrollX+document.documentElement.clientWidth-card.offsetWidth-12;
    card.style.left=Math.max(12+window.scrollX,Math.min(r.left+window.scrollX,maxL))+"px";}
  function makeDraggable(card,handle){
    handle.classList.add("hl-drag");
    handle.addEventListener("mousedown",function(e){
      if(e.target.closest("button"))return;
      e.preventDefault();
      var sx=e.clientX,sy=e.clientY,ox=parseFloat(card.style.left)||0,oy=parseFloat(card.style.top)||0;
      function mv(ev){card.style.left=(ox+ev.clientX-sx)+"px";card.style.top=(oy+ev.clientY-sy)+"px";}
      function up(){document.removeEventListener("mousemove",mv);document.removeEventListener("mouseup",up);}
      document.addEventListener("mousemove",mv);document.addEventListener("mouseup",up);
    });
  }
  function openPanel(hl,anchor){
    closeCard();
    marksOf(hl.id).forEach(function(m){m.classList.add("active");});
    var card=document.createElement("div");card.className="hl-panel";
    card.innerHTML='<div class="hl-head"><span class="hl-quote"></span><span class="hl-actions"><button class="hl-del" title="删除高亮及对话">🗑</button><button class="hl-close" title="隐藏对话">✕</button></span></div><div class="hl-log"></div><div class="chat-input"><textarea class="chat-q" rows="2" placeholder="就选中这段提问…"></textarea><button class="chat-send">发送</button></div>';
    card.querySelector(".hl-quote").textContent="“"+(hl.quote.length>64?hl.quote.slice(0,64)+"…":hl.quote)+"”";
    document.body.appendChild(card);openCard=card;
    var log=card.querySelector(".hl-log"),q=card.querySelector(".chat-q"),send=card.querySelector(".chat-send");
    renderMsgs(log,hl.thread); place(card,anchor); makeDraggable(card,card.querySelector(".hl-head")); q.focus();
    card.querySelector(".hl-close").onclick=function(){closeCard();};
    card.querySelector(".hl-del").onclick=function(){ if(!confirm("删除这个高亮及其对话？"))return;
      marksOf(hl.id).forEach(function(m){var t=document.createTextNode(m.textContent);m.parentNode.replaceChild(t,m);});
      state.highlights=state.highlights.filter(function(x){return x.id!==hl.id;}); saveAll(); closeCard(); };
    function doSend(){var text=q.value.trim(); if(!text)return; if(!srvUp){needServer();return;}
      hl.thread.push({role:"user",content:text}); q.value=""; renderMsgs(log,hl.thread); saveLocal();
      var pend=document.createElement("div");pend.className="msg bot pending";pend.textContent="Claude 思考中…";log.appendChild(pend);log.scrollTop=log.scrollHeight;send.disabled=true;
      askServer({section:hl.section,quote:hl.quote,section_text:sectionText(sectionEl(hl.section)),history:hl.thread.slice(0,-1),question:text})
      .then(function(res){ if(res.ok&&res.j.answer)hl.thread.push({role:"bot",content:res.j.answer});
        else hl.thread.push({role:"error",content:"出错："+(res.j.error||"未知错误")});
        renderMsgs(log,hl.thread);saveAll();send.disabled=false; })
      .catch(function(e){ hl.thread.push({role:"error",content:"请求失败："+e}); renderMsgs(log,hl.thread);saveLocal();send.disabled=false; });
    }
    send.onclick=doSend; q.addEventListener("keydown",function(e){if((e.metaKey||e.ctrlKey)&&e.key==="Enter"){e.preventDefault();doSend();}});
  }

  /* ---------- selection -> ask button -> new highlight ---------- */
  var askBtn=null,pendingRange=null;
  function mdOf(node){var el=node.nodeType===3?node.parentElement:node;return el?el.closest(".md"):null;}
  function ensureAskBtn(){ if(askBtn)return;
    askBtn=document.createElement("button");askBtn.className="hl-ask";askBtn.textContent="💬 提问";askBtn.hidden=true;
    document.body.appendChild(askBtn);
    askBtn.onmousedown=function(ev){ev.preventDefault();};
    askBtn.onclick=function(ev){ev.stopPropagation(); if(pendingRange)createFromRange(pendingRange); hideAsk();};
  }
  function hideAsk(){if(askBtn)askBtn.hidden=true;pendingRange=null;}
  function onSel(){
    var sel=window.getSelection(); if(!sel||sel.isCollapsed||!sel.rangeCount){hideAsk();return;}
    var r=sel.getRangeAt(0),m1=mdOf(r.startContainer),m2=mdOf(r.endContainer);
    if(!m1||m1!==m2){hideAsk();return;}
    if(r.toString().trim().length<2){hideAsk();return;}
    pendingRange=r.cloneRange(); ensureAskBtn();
    var rect=r.getBoundingClientRect(); askBtn.hidden=false;
    askBtn.style.top=(rect.top+window.scrollY-38)+"px";
    askBtn.style.left=(rect.left+window.scrollX)+"px";
  }
  function toast(msg){var t=document.createElement("div");t.className="pr-toast";t.textContent=msg;document.body.appendChild(t);setTimeout(function(){t.remove();},2600);}
  function createFromRange(range){
    var md=mdOf(range.startContainer); if(!md)return;
    var d=md.closest("details[data-section]"); if(!d)return;
    var sec=d.getAttribute("data-section"),quote=range.toString().trim(); if(!quote)return;
    var fm=fullMap(md),idx=fm.full.indexOf(quote);
    if(idx>=0){ var pre=document.createRange();pre.selectNodeContents(md);
      try{pre.setEnd(range.startContainer,range.startOffset);}catch(e){}
      var approx=pre.toString().length,best=idx,bd=Math.abs(idx-approx),p=idx;
      while((p=fm.full.indexOf(quote,p+1))>=0){var dd=Math.abs(p-approx);if(dd<bd){bd=dd;best=p;}}
      idx=best; }
    if(idx<0){toast("这段暂不支持（可能在公式/代码内）");return;}
    var before=fm.full.slice(Math.max(0,idx-24),idx),after=fm.full.slice(idx+quote.length,idx+quote.length+24);
    var hl={id:"h"+(++hlSeq),section:sec,quote:quote,before:before,after:after,thread:[]};
    var r2=buildRange(md,idx,idx+quote.length); if(!r2){toast("无法定位选区");return;}
    wrapRange(r2,hl.id); bindMarks(hl); state.highlights.push(hl); saveAll();
    window.getSelection().removeAllRanges();
    var mk=marksOf(hl.id)[0]; if(mk)openPanel(hl,mk);
  }

  function initServerBar(){
    var bar=document.getElementById("srv"),sel=document.getElementById("modelSel");
    if(sel){sel.onchange=function(){model=sel.value;};model=sel.value;}
    fetch("/api/health").then(function(r){return r.json();}).then(function(){
      srvUp=true;bar.className="srv up";bar.querySelector(".srv-t").textContent="本地服务已连接 · Max";
    }).catch(function(){
      srvUp=false;bar.className="srv down";bar.querySelector(".srv-t").textContent="服务未连接（只读）";
    });
  }

  document.addEventListener("mouseup",function(e){ if(askBtn&&e.target===askBtn)return; setTimeout(onSel,10); });
  document.addEventListener("mousedown",function(e){ if(askBtn&&e.target===askBtn)return; hideAsk(); });
  document.addEventListener("click",function(e){
    if(!openCard)return; if(openCard.contains(e.target))return;
    if(e.target.closest&&e.target.closest("mark.hl"))return; closeCard(); });

  function start(){initSections();reapplyAll();ensureAskBtn();initServerBar();}
  if(document.readyState!=="loading")setTimeout(start,150);else addEventListener("DOMContentLoaded",function(){setTimeout(start,150);});
})();
"""

NOTE_TEMPLATE = """<!doctype html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@</title>
__CDN__
<style>__CSS____CHATCSS__</style>
</head><body>
<div class="progress"></div>
<div class="topbar">
  <a class="home" href="index.html">← 论文索引</a>
  <a class="home reader-link" href="@@READER_HREF@@">📖 精读 PDF</a>
  <div class="spacer"></div>
  <span class="srv down" id="srv"><span class="dot"></span><span class="srv-t">检测本地服务…</span></span>
  <select class="model-sel" id="modelSel" title="对话使用的模型">
    <option value="sonnet">Sonnet</option>
    <option value="opus">Opus</option>
    <option value="haiku">Haiku</option>
  </select>
  <button class="theme-btn" id="themeBtn">🌓 主题</button>
</div>
<script id="chat-data" type="application/json">@@CHATDATA@@</script>
<div class="wrap">
  <nav class="toc">@@TOC@@</nav>
  <main class="content">
    <h1 class="title">@@TITLE@@</h1>
    @@META_CARD@@
    @@SECTIONS@@
  </main>
</div>
<script>__JS__</script>
<script>__CHATJS__</script>
</body></html>
"""

INDEX_TEMPLATE = """<!doctype html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>论文精读索引</title>
<style>__CSS__
.ix-wrap{max-width:1100px;margin:0 auto;padding:28px 20px 80px}
.ix-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:6px}
.ix-head h1{font-size:26px;margin:0}
.ix-head .count{color:var(--muted)}
.ix-sub{color:var(--muted);margin:0 0 18px}
.search{width:100%;padding:11px 14px;font-size:15px;border:1px solid var(--line);
  border-radius:10px;background:var(--panel);color:var(--ink);margin-bottom:12px}
.chips{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:20px}
.chip{border:1px solid var(--line);background:var(--panel);color:var(--muted);
  border-radius:999px;padding:5px 12px;font-size:13px;cursor:pointer}
.chip.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.card{display:flex;flex-direction:column;gap:9px;background:var(--panel);
  border:1px solid var(--line);border-radius:14px;padding:16px 18px;
  box-shadow:var(--shadow);text-decoration:none;color:var(--ink)}
.card:hover{border-color:var(--accent);text-decoration:none;transform:translateY(-2px);transition:.12s}
.card .venue{font-size:12.5px;color:var(--accent);font-weight:600}
.card h3{font-size:16.5px;margin:0;line-height:1.4}
.card .tldr{font-size:13.5px;color:var(--muted);line-height:1.55}
.card .foot{display:flex;gap:6px;flex-wrap:wrap;margin-top:auto}
.empty{color:var(--muted);padding:40px 0;text-align:center}
</style>
</head><body>
<div class="topbar"><span class="home">📚 论文精读</span><div class="spacer"></div>
<button class="theme-btn" id="themeBtn">🌓 主题</button></div>
<div class="ix-wrap">
  <div class="ix-head"><h1>论文精读索引</h1><span class="count">@@COUNT@@ 篇</span></div>
  <p class="ix-sub">按标题 / 会议 / 领域 / 标签搜索，或点标签筛选。</p>
  <input class="search" id="q" placeholder="搜索：标题、会议、领域、标签…">
  <div class="chips" id="chips">@@CHIPS@@</div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" style="display:none">没有匹配的笔记。</div>
</div>
<script>__JS__</script>
<script>
var NOTES=@@DATA@@;
var q=document.getElementById("q"),grid=document.getElementById("grid"),
    empty=document.getElementById("empty"),active=new Set();
function card(n){
  var tags=n.tags.map(function(t){return '<span class="pill">'+t+'</span>';}).join("");
  var st='<span class="status '+(n.status.toUpperCase()==="DONE"?"done":"todo")+'">'+n.status+'</span>';
  return '<a class="card" href="'+n.href+'">'+
    '<div class="venue">'+(n.venue||"TBD")+(n.scope?" · "+n.scope:"")+'</div>'+
    '<h3>'+n.title+'</h3>'+
    (n.tldr?'<div class="tldr">'+n.tldr+'</div>':'')+
    '<div class="foot">'+st+tags+'</div></a>';
}
function render(){
  var term=q.value.trim().toLowerCase();
  var rows=NOTES.filter(function(n){
    if(active.size){for(var t of active)if(n.tags.indexOf(t)<0)return false;}
    if(!term)return true;
    var hay=(n.title+" "+n.venue+" "+n.scope+" "+n.tags.join(" ")+" "+n.tldr).toLowerCase();
    return hay.indexOf(term)>=0;
  });
  grid.innerHTML=rows.map(card).join("");
  empty.style.display=rows.length?"none":"block";
}
q.addEventListener("input",render);
document.querySelectorAll("#chips .chip").forEach(function(c){
  c.onclick=function(){var t=c.dataset.tag;
    if(active.has(t)){active.delete(t);c.classList.remove("on");}
    else{active.add(t);c.classList.add("on");}render();};
});
render();
</script>
</body></html>
"""


### ------------------------------------------------------------------ ###
### Close-reading PDF reader page                                        ###
### ------------------------------------------------------------------ ###

READER_CDN = """
<script src="https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.min.js"></script>
"""

READER_CSS = """
.rd-wrap{max-width:960px;margin:0 auto;padding:16px 12px 120px}
.rd-hint{color:var(--muted);font-size:13px;text-align:center;margin:6px 0 14px}
#pdf{display:flex;flex-direction:column;align-items:center;gap:16px}
.page{position:relative;background:#fff;box-shadow:var(--shadow);border-radius:4px;overflow:hidden}
.page canvas{display:block}
.textLayer{position:absolute;inset:0;overflow:hidden;line-height:1;z-index:2}
.textLayer span{position:absolute;white-space:pre;color:transparent;transform-origin:0 0;cursor:text}
.textLayer span::selection{background:color-mix(in srgb,var(--accent) 40%,transparent)}
.hl-rect{position:absolute;z-index:1;pointer-events:none;border-radius:2px;
  background:color-mix(in srgb,var(--accent) 30%,transparent)}
.hl-rect.active{background:color-mix(in srgb,var(--accent) 48%,transparent);box-shadow:0 0 0 1px var(--accent)}
.textLayer span.over-hl{cursor:pointer}
.rd-loading{color:var(--muted);text-align:center;padding:40px}
.saved-toggle{border:1px solid var(--line);background:var(--panel);color:var(--ink);
  border-radius:8px;padding:6px 10px;cursor:pointer;font-size:13px;position:relative}
.saved-toggle .n{background:var(--accent);color:#fff;border-radius:8px;font-size:10px;padding:0 5px;margin-left:5px}
.saved-list{position:fixed;top:56px;right:14px;width:300px;max-height:70vh;overflow:auto;z-index:45;
  background:var(--panel);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);padding:8px}
.saved-list[hidden]{display:none}
.saved-list h4{margin:6px 8px 8px;font-size:13px;color:var(--muted)}
.saved-item{padding:8px 10px;border-radius:8px;cursor:pointer;border:1px solid transparent}
.saved-item:hover{background:var(--accent-soft);border-color:var(--line)}
.saved-item .p{font-size:11px;color:var(--accent);font-weight:600}
.saved-item .q{font-size:13px;color:var(--ink);line-height:1.45;max-height:52px;overflow:hidden}
.saved-empty{color:var(--muted);font-size:13px;padding:14px;text-align:center}
"""

READER_TEMPLATE = """<!doctype html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>精读 · @@TITLE@@</title>
__CDN__
__READERCDN__
<style>__CSS____CHATCSS____READERCSS__</style>
</head><body>
<div class="topbar">
  <a class="home" href="@@NOTE_HREF@@">← 笔记</a>
  <a class="home" href="index.html">索引</a>
  <span class="rd-title" style="font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:40vw">@@TITLE@@</span>
  <div class="spacer"></div>
  <button class="saved-toggle" id="savedToggle">已保存<span class="n" id="savedN">0</span></button>
  <span class="srv down" id="srv"><span class="dot"></span><span class="srv-t">检测本地服务…</span></span>
  <select class="model-sel" id="modelSel" title="对话使用的模型">
    <option value="sonnet">Sonnet</option><option value="opus">Opus</option><option value="haiku">Haiku</option>
  </select>
  <button class="theme-btn" id="themeBtn">🌓 主题</button>
</div>
<div class="saved-list" id="savedList" hidden><h4>已保存的追问（点条目重看）</h4><div id="savedItems"></div></div>
<div class="rd-wrap">
  <div class="rd-hint">在 PDF 里选中一段文字 → 点「💬 提问」，就这段追问（AI 已预读全文）。对话自动保存。</div>
  <div id="pdf"><div class="rd-loading">正在加载 PDF…</div></div>
</div>
<script>__JS__</script>
<script>__READERJS__</script>
</body></html>
"""

READER_JS = r"""
(function(){
  var SLUG=@@SLUG@@;
  var PDF_URL="/api/pdf?slug="+encodeURIComponent(SLUG);
  var LS="pr-reader:"+SLUG;
  var state={reader:[]};
  try{var ls=JSON.parse(localStorage.getItem(LS)||"null"); if(ls&&ls.reader)state=ls;}catch(e){}
  var srvUp=false, model="sonnet", seq=0;
  state.reader.forEach(function(x){var m=/^r(\d+)$/.exec(x.id||"");if(m)seq=Math.max(seq,+m[1]);if(!x.thread)x.thread=[];});

  function renderBot(el,text){ if(window.renderMarkdown){try{el.innerHTML=window.renderMarkdown(text);
    if(window.hljs)el.querySelectorAll("pre code").forEach(function(b){hljs.highlightElement(b);});return;}catch(e){}}
    el.textContent=text; }
  function renderMsgs(c,thread){ c.innerHTML="";
    (thread||[]).forEach(function(m){var d=document.createElement("div");
      d.className="msg "+(m.role==="user"?"user":(m.role==="error"?"err":"bot"));
      if(m.role==="user")d.textContent=m.content; else renderBot(d,m.content); c.appendChild(d);});
    c.scrollTop=c.scrollHeight; }
  function saveLocal(){try{localStorage.setItem(LS,JSON.stringify(state));}catch(e){}}
  function saveServer(){ if(srvUp)fetch("/api/save",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({slug:SLUG,chats:{reader:state.reader}})}).catch(function(){}); }
  function saveAll(){saveLocal();saveServer();renderSaved();}
  function askServer(payload){ return fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify(Object.assign({slug:SLUG,model:model,section:"PDF 全文精读"},payload))})
    .then(function(r){return r.json().then(function(j){return {ok:r.ok,j:j};});}); }
  function needServer(){alert("本地服务未连接。请先运行 chat.sh，再从 http://localhost 打开本页。");}
  function toast(msg){var t=document.createElement("div");t.className="pr-toast";t.textContent=msg;document.body.appendChild(t);setTimeout(function(){t.remove();},2600);}

  /* ---- resizable/draggable chat panel (same UI as note highlights) ---- */
  var openCard=null;
  function closeCard(){if(openCard){openCard.remove();openCard=null;} markActive();}
  function makeDraggable(card,handle){handle.classList.add("hl-drag");
    handle.addEventListener("mousedown",function(e){ if(e.target.closest("button"))return; e.preventDefault();
      var sx=e.clientX,sy=e.clientY,ox=parseFloat(card.style.left)||0,oy=parseFloat(card.style.top)||0;
      function mv(ev){card.style.left=(ox+ev.clientX-sx)+"px";card.style.top=(oy+ev.clientY-sy)+"px";}
      function up(){document.removeEventListener("mousemove",mv);document.removeEventListener("mouseup",up);}
      document.addEventListener("mousemove",mv);document.addEventListener("mouseup",up);});}
  function openPanel(item,x,y){
    closeCard();
    var card=document.createElement("div");card.className="hl-panel";
    card.innerHTML='<div class="hl-head"><span class="hl-quote"></span><span class="hl-actions"><button class="hl-del" title="删除此追问">🗑</button><button class="hl-close" title="隐藏">✕</button></span></div><div class="hl-log"></div><div class="chat-input"><textarea class="chat-q" rows="2" placeholder="就选中这段提问…"></textarea><button class="chat-send">发送</button></div>';
    card.querySelector(".hl-quote").textContent="p."+item.page+" “"+(item.quote.length>90?item.quote.slice(0,90)+"…":item.quote)+"”";
    document.body.appendChild(card);openCard=card;card._id=item.id;markActive();
    var mL=window.scrollX+document.documentElement.clientWidth-card.offsetWidth-12;
    card.style.left=Math.max(12,Math.min((x||120),mL))+"px";
    card.style.top=((y||120)+window.scrollY)+"px";
    var log=card.querySelector(".hl-log"),q=card.querySelector(".chat-q"),send=card.querySelector(".chat-send");
    renderMsgs(log,item.thread); makeDraggable(card,card.querySelector(".hl-head")); q.focus();
    card.querySelector(".hl-close").onclick=function(){closeCard();};
    card.querySelector(".hl-del").onclick=function(){ if(!confirm("删除这段追问？"))return;
      var pageNum=item.page; state.reader=state.reader.filter(function(z){return z.id!==item.id;});
      saveAll(); closeCard(); redrawPage(pageNum); };
    function doSend(){var text=q.value.trim(); if(!text)return; if(!srvUp){needServer();return;}
      item.thread.push({role:"user",content:text}); q.value=""; renderMsgs(log,item.thread); saveLocal();
      var pend=document.createElement("div");pend.className="msg bot pending";pend.textContent="Claude 思考中…";log.appendChild(pend);log.scrollTop=log.scrollHeight;send.disabled=true;
      askServer({quote:item.quote,history:item.thread.slice(0,-1),question:text})
      .then(function(res){ if(res.ok&&res.j.answer)item.thread.push({role:"bot",content:res.j.answer});
        else item.thread.push({role:"error",content:"出错："+(res.j.error||"未知错误")});
        renderMsgs(log,item.thread);saveAll();send.disabled=false; })
      .catch(function(e){ item.thread.push({role:"error",content:"请求失败："+e}); renderMsgs(log,item.thread);saveLocal();send.disabled=false; });
    }
    send.onclick=doSend; q.addEventListener("keydown",function(e){if((e.metaKey||e.ctrlKey)&&e.key==="Enter"){e.preventDefault();doSend();}});
  }

  /* ---- saved list ---- */
  function renderSaved(){
    document.getElementById("savedN").textContent=state.reader.length;
    var box=document.getElementById("savedItems");
    if(!state.reader.length){box.innerHTML='<div class="saved-empty">还没有保存的追问。</div>';return;}
    box.innerHTML="";
    state.reader.slice().reverse().forEach(function(it){
      var d=document.createElement("div");d.className="saved-item";
      d.innerHTML='<div class="p">p.'+it.page+' · '+(it.thread.filter(function(m){return m.role==="user";}).length)+' 问</div><div class="q"></div>';
      d.querySelector(".q").textContent=it.quote;
      d.onclick=function(){openPanel(it,140,90);};
      box.appendChild(d);
    });
  }

  /* ---- selection -> ask ---- */
  var askBtn=null,pending=null;
  function pageOf(node){var el=node.nodeType===3?node.parentElement:node;return el?el.closest(".page"):null;}
  function ensureAsk(){ if(askBtn)return; askBtn=document.createElement("button");askBtn.className="hl-ask";askBtn.textContent="💬 提问";askBtn.hidden=true;document.body.appendChild(askBtn);
    askBtn.onmousedown=function(e){e.preventDefault();};
    askBtn.onclick=function(e){e.stopPropagation(); if(pending)newThread(pending); hideAsk();}; }
  function hideAsk(){if(askBtn)askBtn.hidden=true;pending=null;}
  function rectsOfRange(r,pg){
    var pr=pg.getBoundingClientRect(),out=[],cr=r.getClientRects();
    for(var i=0;i<cr.length;i++){var b=cr[i]; if(b.width<1||b.height<1)continue;
      out.push([(b.left-pr.left)/pr.width,(b.top-pr.top)/pr.height,b.width/pr.width,b.height/pr.height]);}
    return out;
  }
  function onSel(){ var sel=window.getSelection(); if(!sel||sel.isCollapsed||!sel.rangeCount){hideAsk();return;}
    var r=sel.getRangeAt(0),pg=pageOf(r.startContainer);
    if(!pg||!document.getElementById("pdf").contains(pg)){hideAsk();return;}
    var quote=sel.toString().trim().replace(/\s+/g," "); if(quote.length<3){hideAsk();return;}
    pending={page:+pg.dataset.page,quote:quote,rects:rectsOfRange(r,pg)}; ensureAsk();
    var rect=r.getBoundingClientRect(); askBtn.hidden=false;
    askBtn.style.top=(rect.top+window.scrollY-38)+"px"; askBtn.style.left=(rect.left+window.scrollX)+"px"; }
  function newThread(p){ var item={id:"r"+(++seq),page:p.page,quote:p.quote,thread:[],rects:p.rects||[]};
    state.reader.push(item); saveAll(); redrawPage(item.page); window.getSelection().removeAllRanges();
    var b=askBtn.getBoundingClientRect(); openPanel(item,b.left,b.bottom); }

  /* ---- highlight overlays on the PDF ---- */
  function redrawPage(pageNum){
    var pg=document.querySelector('.page[data-page="'+pageNum+'"]'); if(!pg)return;
    pg.querySelectorAll(".hl-rect").forEach(function(n){n.remove();});
    var W=pg.offsetWidth,H=pg.offsetHeight;
    state.reader.forEach(function(it){ if(it.page!==pageNum||!it.rects)return;
      it.rects.forEach(function(rc){var d=document.createElement("div");d.className="hl-rect";d.dataset.id=it.id;
        d.style.left=(rc[0]*W)+"px";d.style.top=(rc[1]*H)+"px";d.style.width=(rc[2]*W)+"px";d.style.height=(rc[3]*H)+"px";
        pg.appendChild(d);});
    });
    markActive();
  }
  function redrawAll(){ document.querySelectorAll(".page").forEach(function(pg){redrawPage(+pg.dataset.page);}); }
  function markActive(){ document.querySelectorAll(".hl-rect").forEach(function(d){
    d.classList.toggle("active", !!(openCard&&openCard._id&&d.dataset.id===openCard._id)); }); }
  function hitTest(pg,x,y){ var page=+pg.dataset.page;
    for(var i=state.reader.length-1;i>=0;i--){var it=state.reader[i]; if(it.page!==page||!it.rects)continue;
      for(var j=0;j<it.rects.length;j++){var rc=it.rects[j];
        if(x>=rc[0]&&x<=rc[0]+rc[2]&&y>=rc[1]&&y<=rc[1]+rc[3])return it;}}
    return null; }

  /* ---- PDF rendering (manual selectable text layer) ---- */
  function renderPage(pdf,num,container,fitw){
    return pdf.getPage(num).then(function(page){
      var v1=page.getViewport({scale:1}); var scale=Math.min(fitw/v1.width,2.0);
      var vp=page.getViewport({scale:scale});
      var pageDiv=document.createElement("div");pageDiv.className="page";pageDiv.dataset.page=num;
      pageDiv.style.width=vp.width+"px";pageDiv.style.height=vp.height+"px";
      var canvas=document.createElement("canvas");var ratio=window.devicePixelRatio||1;
      canvas.width=Math.floor(vp.width*ratio);canvas.height=Math.floor(vp.height*ratio);
      canvas.style.width=vp.width+"px";canvas.style.height=vp.height+"px";
      var ctx=canvas.getContext("2d");ctx.scale(ratio,ratio);
      pageDiv.appendChild(canvas);
      var tl=document.createElement("div");tl.className="textLayer";pageDiv.appendChild(tl);
      container.appendChild(pageDiv);
      return page.render({canvasContext:ctx,viewport:vp}).promise.then(function(){
        return page.getTextContent();
      }).then(function(tc){
        tc.items.forEach(function(it){ if(!it.str)return;
          var tx=pdfjsLib.Util.transform(vp.transform,it.transform);
          var fs=Math.hypot(tx[2],tx[3]); if(!fs)return;
          var s=document.createElement("span");s.textContent=it.str;
          s.style.left=tx[4]+"px";s.style.top=(tx[5]-fs)+"px";
          s.style.fontSize=fs+"px";s.style.fontFamily="sans-serif";
          var sx=Math.hypot(tx[0],tx[1]); if(sx&&fs)s.style.transform="scaleX("+((tx[0]/sx)||1)+")";
          tl.appendChild(s);
        });
        redrawPage(num);
      });
    });
  }
  function loadPDF(){
    if(!window.pdfjsLib){document.getElementById("pdf").innerHTML='<div class="rd-loading">PDF.js 加载失败（需要联网）。</div>';return;}
    pdfjsLib.GlobalWorkerOptions.workerSrc="https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.worker.min.js";
    var cont=document.getElementById("pdf");
    var fitw=Math.min(cont.clientWidth-4,900);
    pdfjsLib.getDocument(PDF_URL).promise.then(function(pdf){
      cont.innerHTML="";
      var chain=Promise.resolve();
      for(var i=1;i<=pdf.numPages;i++){(function(n){chain=chain.then(function(){return renderPage(pdf,n,cont,fitw);});})(i);}
      return chain;
    }).catch(function(err){
      cont.innerHTML='<div class="rd-loading">无法加载 PDF：'+err+'<br>请确认本地服务在跑，且该论文有 &lt;slug&gt;.pdf 副本。</div>';
    });
  }

  function initBars(){
    var bar=document.getElementById("srv"),sel=document.getElementById("modelSel");
    if(sel){sel.onchange=function(){model=sel.value;};model=sel.value;}
    fetch("/api/health").then(function(r){return r.json();}).then(function(){ srvUp=true;bar.className="srv up";bar.querySelector(".srv-t").textContent="本地服务已连接 · Max";
      return fetch("/api/chatdata?slug="+encodeURIComponent(SLUG)).then(function(r){return r.json();}).then(function(d){ if(d&&d.reader){state.reader=d.reader;state.reader.forEach(function(x){if(!x.thread)x.thread=[];if(!x.rects)x.rects=[];}); saveLocal(); renderSaved(); redrawAll();} });
    }).catch(function(){ srvUp=false;bar.className="srv down";bar.querySelector(".srv-t").textContent="服务未连接（PDF/对话不可用）"; });
    var st=document.getElementById("savedToggle"),list=document.getElementById("savedList");
    st.onclick=function(){list.hidden=!list.hidden;};
    var tb=document.getElementById("themeBtn");
    if(tb)tb.onclick=function(){var cur=document.documentElement.getAttribute("data-theme");
      var next=cur==="dark"?"light":(cur==="light"?"dark":(matchMedia("(prefers-color-scheme:dark)").matches?"light":"dark"));
      document.documentElement.setAttribute("data-theme",next);try{localStorage.setItem("pr-theme",next);}catch(e){}};
    try{var t=localStorage.getItem("pr-theme");if(t)document.documentElement.setAttribute("data-theme",t);}catch(e){}
  }
  document.addEventListener("mouseup",function(e){ if(askBtn&&e.target===askBtn)return; setTimeout(onSel,10); });
  document.addEventListener("mousedown",function(e){ if(askBtn&&e.target===askBtn)return; hideAsk(); });
  document.getElementById("pdf").addEventListener("click",function(e){
    var sel=window.getSelection(); if(sel&&!sel.isCollapsed)return;      // a drag-selection, not a click
    var pg=e.target.closest&&e.target.closest(".page"); if(!pg)return;
    var pr=pg.getBoundingClientRect();
    var it=hitTest(pg,(e.clientX-pr.left)/pr.width,(e.clientY-pr.top)/pr.height);
    if(it)openPanel(it,e.clientX,e.clientY);
  });

  function start(){ renderSaved(); ensureAsk(); initBars(); loadPDF(); }
  if(document.readyState!=="loading")setTimeout(start,120);else addEventListener("DOMContentLoaded",function(){setTimeout(start,120);});
})();
"""


def render_reader_html(note, slug):
    tpl = assemble_reader(READER_TEMPLATE)
    return (tpl
            .replace("@@TITLE@@", html.escape(note["title"]))
            .replace("@@NOTE_HREF@@", html.escape(slug + ".html", quote=True))
            .replace("@@SLUG@@", json.dumps(slug).replace("</", "<\\/")))


def assemble(tpl):
    return (tpl.replace("__CDN__", CDN)
               .replace("__CSS__", BASE_CSS)
               .replace("__CHATCSS__", CHAT_CSS)
               .replace("__JS__", RENDER_JS)
               .replace("__CHATJS__", CHAT_JS))


def assemble_reader(tpl):
    return (tpl.replace("__CDN__", CDN)
               .replace("__READERCDN__", READER_CDN)
               .replace("__CSS__", BASE_CSS)
               .replace("__CHATCSS__", CHAT_CSS)
               .replace("__READERCSS__", READER_CSS)
               .replace("__JS__", RENDER_JS)
               .replace("__READERJS__", READER_JS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes", default="notes")
    ap.add_argument("--out", default="site")
    args = ap.parse_args()

    md_files = []
    for root, _, files in os.walk(args.notes):
        for f in sorted(files):
            if f.endswith(".md"):
                md_files.append(os.path.join(root, f))

    if not md_files:
        print("No .md notes found under %s/" % args.notes)
        return 0

    os.makedirs(args.out, exist_ok=True)
    note_tpl = assemble(NOTE_TEMPLATE)
    cards = []

    for path in md_files:
        note = parse_note(path)
        slug = os.path.splitext(os.path.basename(path))[0]
        out_name = slug + ".html"
        chat_path = os.path.join(os.path.dirname(path), slug + ".chat.json")
        chat_data = {}
        if os.path.exists(chat_path):
            try:
                chat_data = json.load(open(chat_path, encoding="utf-8"))
            except Exception:
                chat_data = {}
        with open(os.path.join(args.out, out_name), "w", encoding="utf-8") as fh:
            fh.write(render_note_html(note, note_tpl, slug, chat_data))
        with open(os.path.join(args.out, slug + ".reader.html"), "w", encoding="utf-8") as fh:
            fh.write(render_reader_html(note, slug))
        m = note["meta"]
        cards.append({
            "title": note["title"],
            "venue": m.get("Venue / Year", "").strip(),
            "scope": m.get("Scope / Subfield", "").strip(),
            "tags": split_tags(m.get("Tags", "")),
            "status": m.get("Status", "TODO").strip() or "TODO",
            "tldr": note["tldr"],
            "href": out_name,
        })
        print("  rendered", out_name)

    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_index_html(cards, assemble(INDEX_TEMPLATE)))
    print("Built %d note(s) + index.html -> %s/" % (len(cards), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
