---
description: 精读一篇论文，做批判性分析，整理中文笔记，并按项目索引规范回填
argument-hint: <PDF 路径 / URL / arXiv / 标题>
---

使用 `paper-deep-reading` skill 精读这篇论文：$ARGUMENTS

要求：
- 做批判性分析，整理成结构化中文笔记，笔记存到 `notes/robotics/`。
- 严格按 `.claude/skills/paper-deep-reading/references/note-schema.md` 的模板。
- TL;DR 之后必须有一段够狠的 `毒舌评论`。
- 完成后按 `CLAUDE.md` 的流程回填 `README.md` 索引，并只 stage 本次相关文件后 commit（有 remote 才 push）。

如果没有提供论文来源，先问用户要 PDF、URL 或标题。
