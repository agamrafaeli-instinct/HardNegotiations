# Hard Negotiations agent instructions

This repository is the persistent source of truth for the book. Before any book work, read `.agents/skills/book-github/SKILL.md`, the latest `src/**/*.md`, and the authoritative JSON files under `editorial/data/`. For engineering changes, read the root and editorial READMEs and inspect relevant tests too. User instructions govern the requested task; do not infer personal details from IDs or fill gaps without authorization.

- `src/` contains only actual literary text, in Markdown. Do not create placeholder chapters or duplicate manuscript content elsewhere.
- `web/` contains application code and ignored generated HTML. Build the reading site only from `src/` and public site assets; never copy editorial files or private research into it.
- `editorial/` contains structured decisions, the cumulative Correction Ledger, research, schemas, reports and validation tools. JSON is authoritative; SQLite and reports are disposable outputs.
- Preserve all existing files and unrelated changes. Read the latest working tree, not only a previous chat or committed snapshot.
- Names, careers, individual ages and histories are undecided until the author supplies or approves them. At least half the protagonists must be female. Treat provisional decisions as provisional.
- Check every applicable correction, including binding HN-001, before new prose or plot proposals. Its authoritative wording and structured rule live in `editorial/data/corrections.json`.
- Never silently overwrite or delete canon, decisions or ledger history. Append independent records with permanent IDs, provenance, effective fictional periods and supersession references. AI suggestions remain `proposed`; only explicit author decisions may be `committed`.
- Use the query tools to answer structured questions. Clearly distinguish established, proposed and undecided facts; cite decision IDs. Record genuine dependencies for impact analysis.
- Run editorial validation, relevant tests and the site build before reporting completion. Passing mechanical checks does not replace manual review of prose against canon. Report gaps and unresolved conflicts candidly.
- Commit only when explicitly asked. Review `git diff` and `git status`, stage only requested files, and preserve unrelated changes. Push only when explicitly asked, after checking the intended remote and branch. Repository creation and Pages publication also require explicit instructions. A local preview does not authorize any of these actions.
- Report changed files, validation outcomes and remaining limitations. Include a commit link only if a commit was actually created and a verified remote URL is available; otherwise report the local hash or state that no commit was made.
