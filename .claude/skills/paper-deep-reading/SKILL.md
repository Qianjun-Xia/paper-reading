---
name: paper-deep-reading
description: Deep-read academic papers and produce structured Chinese research notes with critical analysis. Use when the user provides a paper title, DOI, arXiv/publisher/GitHub/PDF URL, local PDF, or asks to 精读, 阅读, 整理, 总结, 复现, 归纳贡献, 分析实验, 批判性分析, 比较相关工作, or maintain a paper-reading repository index. Defaults to a robotics / embodied-AI focus.
---

# Paper Deep Reading

## Overview

Use this skill to turn a paper into a durable Chinese research note, not a loose summary. Prioritize factual grounding, explicit uncertainty, and connections to the user's existing paper-reading repository.

For the full note schema, read `references/note-schema.md` when creating or revising a note file.

## Workflow

1. Resolve the paper source.
   - If the user gives a local PDF, read it directly.
   - If the user gives a URL, open or download the paper from that URL.
   - If the user gives only a title, search for an official source first: arXiv, publisher page, author page, DOI, conference page, or project page.
   - When working inside a paper-reading repo, search `README.md`, `notes/`, `papers/`, and `literature/` for existing notes or local copies before creating a new note.
   - Record the source URL and access path in the note.
   - If metadata is uncertain, mark it as `Unknown` or `TBD`; do not invent venue, year, code, dataset, or claims.

2. Extract core metadata.
   - Title, authors, venue, year, paper link, code link, dataset link, artifact link, scope/subfield, topic tags, and reading status.
   - For robotics / embodied-AI papers, set `Scope / Subfield` to the narrow research lane, such as `操纵 (Manipulation)`, `抓取 (Grasping)`, `视觉-语言-动作 (VLA)`, `模仿学习 (Imitation Learning)`, `强化学习控制 (RL Control)`, `运动规划 (Motion Planning)`, `仿真到现实 (Sim2Real)`, `数字孪生 (Digital Twin)`, `世界模型 (World Model)`, `导航 (Navigation)`, `人形运动 (Humanoid Locomotion)`, `双手协作 (Bimanual)`, or `触觉感知 (Tactile Sensing)`.
   - For robotics papers, add tags such as `VLA`, `Manipulation`, `Grasping`, `Locomotion`, `Navigation`, `Imitation Learning`, `Reinforcement Learning`, `Diffusion Policy`, `World Model`, `Sim2Real`, `Gaussian Splatting`, `Digital Twin`, `Humanoid`, `Bimanual`, `Tactile`, `Benchmark`, `Dataset`, or `Foundation Model` when supported by the paper.

3. Read in three passes.
   - Pass 1: Abstract, introduction, conclusion. Identify the problem, essential motivation, basic idea, claimed contributions, and main result. Do not stop at surface motivation; distinguish the real pain point, missing capability, broken assumption, or research gap that makes the paper worth doing.
   - Pass 2: Method, system design, assumptions, algorithms, policy/model architecture, and definitions. Extract the paper's actual mechanism instead of paraphrasing only at a high level. Reconstruct how the basic idea could be derived from the motivation and then developed into the concrete method.
   - Pass 3: Evaluation, tables, figures, ablations, real-robot vs simulation results, case studies, limitations, and related work. Check whether the experiments support the claims.

4. Extract evidence artifacts.
   - Inventory the paper's central figures, tables, equations, algorithms, and definitions.
   - Include the artifacts that carry the paper's main claims; if the user asks for exhaustive notes, include every figure, table, and important equation.
   - For formulas and algorithms, preserve the paper's notation and check for variable meaning, ranges, missing operators, and consistency with the surrounding text.
   - For tables and figures, state what each one is evidence for instead of only describing its appearance. For robotics, pay attention to success-rate tables, task suites, and sim-vs-real gaps.

5. Position against prior work.
   - Identify the closest prior work and the paper's claimed delta.
   - Distinguish method novelty, setting novelty, data novelty, and finding novelty.
   - If the delta depends on recent work or post-publication impact, search current sources and cite them.

6. Run a critical synthesis pass.
   - Ask whether the work is convincing, useful, reproducible, and well-scoped.
   - Check the core questions: what problem is being solved, what prior practice failed to handle, what is new, who benefits, what can go wrong, what it costs to reproduce or deploy, and whether the experiments actually test the claim.
   - Check whether the method really follows from the stated motivation, or whether the motivation is mostly post-hoc framing.
   - Use this as an internal analysis pass. Do not create a separate critical-review section in the final note.
   - Convert the judgment into the final note's `Strengths`, `Limitations`, and `My Takeaways` sections.
   - Keep attribution clear in prose when needed: separate what the paper demonstrates from what the reader concludes.
   - Make critique concrete: unrealistic setup assumptions, cherry-picked tasks, weak baselines, narrow or synthetic-only evaluation, tiny real-robot sample sizes, missing ablation, sim-only claims with no real deployment, sim-to-real gap ignored, brittle perception assumptions, unfair compute budgets, reproducibility gap, hardware cost, or unclear real-world impact.
   - If evaluating post-publication impact, adoption, or follow-up work, search the web in the same turn and cite the sources used. Do not cite impact from memory.

7. Write the note in Chinese.
   - Use the schema in `references/note-schema.md`.
   - Keep paper terms precise; preserve key English terms in parentheses when translation may lose meaning.
   - Separate the authors' claims from your analysis.
   - Give special attention to `Motivation and Basic Idea`: explain the most fundamental reason the paper exists and the simplest idea the method is built on.
   - Keep `Background` concise: record only the chain from background to problem to gap. Do not write a long textbook-style background section.
   - Treat `Assumptions / Setup` as optional. Include it when assumptions materially affect correctness, safety, generalization, or applicability (e.g. observation space, action space, object set, environment, hardware, calibration); otherwise write `N/A` or omit fine detail.
   - In `Method`, analyze how the basic idea becomes the concrete method. Ground this in the paper's text, related work, assumptions, ablations, or system constraints; if the logic is inferred, label it as inference.
   - After `TL;DR`, add a short `毒舌评论`: one sharp paragraph or 2-3 bullets that gives a hard, fact-grounded judgment on the paper's real value, biggest weakness, possible overclaim, or most fragile assumption. It must not be a summary. Make the verdict sting, but do not invent defects or state uncertain criticisms as facts.
   - Keep `Evaluation` focused on experiment idea, evaluation metrics, and results. Include task suite, baselines, sim-vs-real setup, or key figures only when they are necessary to understand the result.
   - End with connections to prior/future papers and questions worth revisiting.

8. Maintain the repository index when working inside a paper-reading repo.
   - If `README.md` contains a conference index, update the correct venue/year entry.
   - Change status from `TODO` to `DONE` only after a note file exists.
   - Link the index entry to the note file and keep the paper URL accessible.
   - If the venue/year is unknown, add an `Unknown / TBD` section rather than guessing.

9. Render the human-facing HTML. Markdown is the source of truth; the HTML in `site/` is what people read and what gets shared.
   - Save the paper's full extracted text next to the note as `<slug>.paper.txt` (same basename as the `.md`). The in-note chat (step 11) uses it to ground answers in the actual paper. If you read a PDF, dump its text there (e.g. `pdftotext -layout paper.pdf "notes/robotics/<slug>.paper.txt"`); if only a URL/HTML was available, save the cleaned article text.
   - If you have the PDF, also save it as `<slug>.pdf` next to the note. It powers the close-reading window (step 10): a per-paper PDF reader (`site/<slug>.reader.html`) where selecting a passage opens a chat about it, grounded on the full paper. PDFs are gitignored by default (large), so this is a local-only convenience.
   - After writing or revising a note, run the build script from the repo root:
     ```bash
     python3 .claude/skills/paper-deep-reading/scripts/build_html.py --notes notes --out site
     ```
   - It regenerates every note page plus `site/index.html` (a searchable / tag-filterable overview). It uses only the Python standard library, so no `pip install` is needed.
   - The build is derived output. Never hand-edit files in `site/`; change the `.md` note (or `scripts/build_html.py` for styling) and rebuild. The build re-embeds any saved chat from `<slug>.chat.json`, so rebuilding never loses conversation history.
   - Section behavior is driven by the note's `##` headings, so keep the schema headings stable. `TL;DR`, `毒舌评论`, `Motivation and Basic Idea`, and `Method` open by default; `毒舌评论` renders as a highlighted callout. `$...$` / `$$...$$` become KaTeX; fenced code blocks get syntax highlighting.
   - To preview a rendered page, open `site/index.html` in a browser, or surface the note's `.html` to the user.

10. In-note chat (per-section Q&A). Each rendered section has a 💬 button that opens a chat grounded in the paper + the note + that section. It is served by a companion server that answers via the Claude Code CLI, so it uses the user's claude.ai / Max login (no separate API key).
   - The server: `python3 .claude/skills/paper-deep-reading/scripts/serve.py --port 8765` (options: `--model sonnet|opus|haiku`). Open the printed `http://localhost:8765/` and click 💬 on any section. Opening the raw file without the server still shows saved history read-only.
   - It runs `claude -p` with `ANTHROPIC_API_KEY` unset (forces Max login) in a neutral temp cwd (so this repo's CLAUDE.md / skills do not leak into the answer), grounded on `<slug>.md` and `<slug>.paper.txt`.
   - Chat persists two ways: browser `localStorage` (instant) and, via the server, `<slug>.chat.json` next to the note plus re-embedding into `site/<slug>.html`. So history is git-trackable and travels with the shared HTML.
   - Selection-to-ask: selecting text in the note body pops a 💬 button; clicking it colors that span and opens a thread anchored to it (grounded on the selected quote + section + paper). ✕ hides the thread (highlight stays); clicking the highlight reopens it; 🗑 deletes it. The chat panel is resizable (drag its bottom-right corner) and draggable (drag its header). Highlights are anchored by text quote + surrounding context so they survive rebuilds/reloads.
   - Close-reading window (`site/<slug>.reader.html`, linked from the note topbar as "📖 精读 PDF"): a PDF.js reader of `<slug>.pdf`, served by the companion server at `/api/pdf?slug=`. Selecting a passage in the PDF opens the same resizable chat panel, grounded on the full paper; threads persist under the `reader` key and are listed in a "已保存" sidebar (click to reopen). Needs the server running.
   - `<slug>.chat.json` schema: `{"sections": {heading: [msgs]}, "highlights": [{id, section, quote, before, after, thread}], "reader": [{id, page, quote, thread}]}`. The server merges per top-level key on save (so the note page and the reader never clobber each other). Old `{heading: [msgs]}` files still load (auto-migrated).
   - This is user-facing tooling; do not start the server yourself unless asked. Just make sure `<slug>.paper.txt` exists so answers are well-grounded.

11. Sync the completed note to GitHub when working inside a Git-backed paper-reading repository.
   - After the note, index, and HTML are updated, run `git status --short`.
   - Stage only files touched by this paper-reading task, usually `README.md`, the note and its `<slug>.paper.txt` / `<slug>.chat.json` under `notes/robotics/`, the regenerated files under `site/`, and any intentionally created paper-specific assets.
   - Do not stage unrelated user changes.
   - Commit with `Add paper note: <short paper title>` for a new note or `Update paper note: <short paper title>` for a revision.
   - Push immediately with `git push` (only if a remote is configured).
   - If there are no changes, do not create an empty commit. If push fails, report the error clearly and leave the local commit intact.

## Output Files

When the user wants notes saved in the current repo:

- Place robotics notes under `notes/robotics/`.
- Use filenames like `【VENUE'YEAR】short-title.md`, such as `【CoRL'2024】gausstwin.md` or `【RSS'2025】paper-short-title.md`.
- Use the same prefix in the note title: `# 【VENUE'YEAR】Paper Title`.
- If the venue or year is unknown, use `【TBD】short-title.md`.
- Prefer editing an existing note over creating duplicates for the same paper.

## Quality Bar

- Do not rely on abstract-only summaries unless the paper cannot be accessed; state that limitation clearly.
- The `毒舌评论` must be meaningfully sharper than the TL;DR. If it could be mistaken for a neutral summary, rewrite it.
- Do not overclaim novelty; describe novelty as the paper frames it and compare to related work when available.
- Do not omit assumptions. For robotics and embodied-AI papers, the observation/action space, object set, environment, and sim-vs-real setup often determine whether the result is meaningful.
- Preserve equations, algorithms, and important definitions when they are central to the paper.
- Preserve the evidence trail: key figures, tables, task suites, metrics, and ablations should be traceable to the claims they support.
- Prefer specific critique: unrealistic setup, weak baseline, narrow or sim-only evaluation, tiny real-robot sample, missing ablation, ignored sim-to-real gap, or external validity issue.
