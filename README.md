# Paper Deep Reading — a Claude Code skill

一个基于 **Claude Code** 的论文精读工作流:把一篇论文变成结构化的**中文深读笔记**(带批判性「毒舌评论」),渲染成可交互的 HTML,并支持**就地追问**——在笔记的任意 section 或 PDF 的任意段落划词,直接和一个**已预读全文**的 AI 对话,对话持久保存。全程走 **claude.ai / Max 订阅**,不需要额外的 Anthropic API key。

> 改编自 [LazyDreamingDog/paper-reading-workflow](https://github.com/LazyDreamingDog/paper-reading-workflow)(原项目基于 Codex),移植为 Claude Code 的 skill,并新增 HTML 渲染层、就地追问、PDF 精读窗口。默认机器人 / 具身 AI 方向,改 scope/tags 即可用于任意领域。

## 它能做什么

- **精读**:说「精读这篇论文:<PDF / arXiv / URL / 标题>」或 `/paper <来源>`,Claude 按三遍阅读法产出结构化中文笔记到 `notes/`。
- **渲染**:Markdown 是源,自动构建成 `site/` 里的 HTML —— 折叠区块、KaTeX 公式、代码高亮、tag、可搜索索引页、深浅色主题。
- **就地追问(section 级 / 划词)**:HTML 每个 section 有 💬,选中一段还能划词提问;回答**基于论文全文 + 你所在的段落**,对话自动存回。
- **PDF 精读窗口**:每篇一个 PDF 阅读器,在 PDF 里划词提问、选中处染色、点击重看对话。
- **走 Max,不花 API key**:对话后端是 `claude -p`(Claude Code CLI),运行时 `unset ANTHROPIC_API_KEY` 以回落到 claude.ai / Max 登录。

## 安装

**方式 A:作为项目 skill(推荐)。** 把本仓库 clone 下来当你的论文库根目录,或把 `.claude/` 和 `CLAUDE.md` 复制进你已有的项目:

```bash
git clone <this-repo> paper-reading && cd paper-reading
```

Claude Code 会自动发现 `.claude/skills/paper-deep-reading/`。

**方式 B:作为全局 skill。** 把 `.claude/skills/paper-deep-reading/` 复制到 `~/.claude/skills/`,对所有项目可用。

**依赖**:Python 3(纯标准库,构建脚本零 pip 依赖);渲染库(marked / KaTeX / highlight.js / PDF.js)在浏览器里走 CDN,看时需联网;可选 `pdftotext`(poppler)用于把 PDF 抽成文本供对话接地。

## 用法

```text
精读这篇论文:<PDF 路径 / arXiv / URL / 标题>      # 自然语言触发
/paper <来源>                                      # slash command
```

看笔记 / 开就地追问服务:

```bash
# 构建 HTML（Markdown → site/）
python3 .claude/skills/paper-deep-reading/scripts/build_html.py --notes notes --out site

# 启动对话服务并打开索引页（用 Max，不花 API key）
bash .claude/skills/paper-deep-reading/scripts/chat.sh 8765
# 或 slash command： /paper-chat [笔记html]
```

然后浏览器打开它输出的 `http://localhost:8765/`,点任意 section 的 💬,或进「📖 精读 PDF」窗口划词提问。

## 结构

```
.
├── CLAUDE.md                       # 项目级流程指令（精读→写笔记→渲染→回填索引→commit）
├── .claude/
│   ├── commands/
│   │   ├── paper.md                # /paper       精读一篇论文
│   │   └── paper-chat.md           # /paper-chat  启动就地追问服务并打开网页
│   └── skills/paper-deep-reading/
│       ├── SKILL.md                # 精读 skill（工作流 + 质量标准）
│       ├── references/note-schema.md
│       └── scripts/
│           ├── build_html.py       # Markdown → HTML 渲染（纯标准库）
│           ├── serve.py            # 就地追问伴随服务（Claude Code CLI / Max 后端）
│           └── chat.sh             # 一键启动服务 + 打开网页
├── notes/                          # 你的笔记：<slug>.md（源）+ <slug>.paper.txt（全文接地）+ <slug>.chat.json（对话）
│   ├── robotics/
│   └── vision/
└── site/                           # 渲染出的 HTML（构建生成，不入库）
```

`.gitignore` 默认忽略 `*.pdf`、`*.paper.txt`(论文全文,版权)、`*.chat.json`(对话历史)—— 这些留在你本地供精读窗口接地,但不会入库。

## 就地追问的原理

- 前端(HTML)把「你所在的 section / 划词的原文 + 问题」POST 到本地服务;服务从磁盘读 `<slug>.md` 与 `<slug>.paper.txt` 拼成上下文,跑 `claude -p`,在中立临时目录执行(不误读本仓库的 CLAUDE.md / skill)。
- **不需要 API key**:服务在调用时 `unset ANTHROPIC_API_KEY`,让 CLI 回落到 claude.ai / Max 登录。前提是你的 `claude` CLI 已登录 claude.ai。
- 对话持久化:localStorage + `<slug>.chat.json`(可选入库)+ 注入回 HTML,历史跟着文件走。

## 许可 / 致谢

Based on the Codex-based [paper-reading-workflow](https://github.com/LazyDreamingDog/paper-reading-workflow); ported to Claude Code with an HTML render layer, in-note chat, and a PDF close-reading window.
