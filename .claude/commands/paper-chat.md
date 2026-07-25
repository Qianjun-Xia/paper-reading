---
description: 启动就地追问服务并打开论文笔记网页（用 claude.ai / Max，不花 API key）
argument-hint: "[笔记html文件名，默认 index.html]"
---

运行启动脚本，启动就地追问的伴随服务（若已在跑则复用），并在浏览器打开笔记网页：

```bash
bash .claude/skills/paper-deep-reading/scripts/chat.sh 8765 "${ARGUMENTS:-index.html}"
```

执行后把打开的地址告诉用户；若脚本报无法自动打开浏览器，则明确给出 `http://localhost:8765/` 让用户手动访问。
