# Paper Reading Workflow

This repository is a Git-backed paper-reading library. Notes are written in Chinese with critical analysis, using the `paper-deep-reading` skill in `.claude/skills/`.

## Paper Reading

When reading a paper (the user says 精读 / 读一下 / gives a PDF, URL, or title), use the `paper-deep-reading` skill and follow its workflow. Then:

1. Resolve the paper source and create or update one note under `notes/robotics/`.
2. Update the `README.md` conference index for the paper (if an index exists).
3. Verify the generated note uses the current template (`.claude/skills/paper-deep-reading/references/note-schema.md`) and includes:
   - `Motivation and Basic Idea`
   - `毒舌评论`
   - concise `Background`: background -> problem -> gap
   - focused `Evaluation`: experiment idea, metrics, results
4. Render HTML from Markdown (Markdown is the source; `site/` is the human-facing output):
   ```bash
   python3 .claude/skills/paper-deep-reading/scripts/build_html.py --notes notes --out site
   ```
   Never hand-edit `site/`; edit the `.md` and rebuild.
5. Run `git status --short`.
6. Stage only files touched by this paper-reading task, usually:
   - `README.md`
   - `notes/robotics/<slug>.md` and its `<slug>.paper.txt` (paper full text, grounds the in-note chat)
   - `notes/robotics/<slug>.chat.json` if any in-note chat was saved
   - regenerated files under `site/`
   - any paper-specific assets if they were intentionally created
7. Commit with:

   ```bash
   git commit -m "Add paper note: <short paper title>"
   ```

   Use `Update paper note: <short paper title>` when revising an existing note.

8. Push immediately (only if a remote is configured):

   ```bash
   git push
   ```

9. If there are no changes, do not create an empty commit. If push fails, report the error clearly and leave the local commit intact.

Do not stage or commit unrelated user changes.
