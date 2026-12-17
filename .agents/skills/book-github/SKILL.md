---
name: book-github
description: Read, write and develop the Hard Negotiations manuscript, maintain its editorial canon and Correction Ledger, answer structured book questions, and validate or deliver explicitly requested Git changes in this repository.
---

# Book GitHub workflow

Resolve all paths from this repository's root. Read root `AGENTS.md`, `README.md`, `editorial/README.md`, the latest `src/**/*.md` and `editorial/data/*.json` before book work. The current working tree is the persistent authority across conversations; previous chat recollections are not a substitute.

## Read and answer

Use `python3 editorial/tools/editorial.py query <report>` for `professions`, `finances`, `missing`, `contradictions` and `impact`. Pass `--at YYYY-MM-DD` for time-specific reports or `--decision ID` for impact. Queries rebuild an in-memory database from current JSON. Refer to decision IDs and distinguish `UNDECIDED` from author-proposed and committed facts. Read source JSON for noncommitted proposals. If validation blocks a query, report and resolve the conflict rather than guessing the answer. Generated SQLite is never the authority.

## Write and record

Write requested literary material only to `src/`, without placeholders or parallel copies. Read all applicable canon and corrections before drafting; never infer missing names, professions, ages or histories from the stable identity IDs. When authorized to suggest new details, keep them visibly proposed and separate from committed canon. Preserve the female protagonist requirement and the provisional retreat date.

Record each independent assertion in `editorial/data/decisions.json` with a new stable ID, subject, attribute, value, status, source provenance, fictional effective interval, supersession reference and genuine dependency IDs. Use the schema and editorial guide for exact fields and temporal semantics. Record corrections in the cumulative `editorial/data/corrections.json` ledger with the author's exact statement, scope and structured rule. Preserve HN-001 and every historical record. Never edit old records to change their status; append a successor. Only explicit author approval justifies committed author provenance. Research and AI suggestions do not commit themselves.

Use the missing-decision report to expose gaps. Use impact traversal plus subject, timeline and manuscript searches before a proposed plot change. Explain unrecorded dependencies and unresolved author choices. Store requested editorial reports under `editorial/generated/` unless the author requests a versioned report, then keep it elsewhere within `editorial/`. Never copy book passages into reports; refer to manuscript paths and headings.

## Validate and preview

Run from the root:

```sh
python3 editorial/tools/editorial.py validate
python3 editorial/tools/editorial.py build
python3 -m unittest discover -s editorial/tests -v
python3 web/build.py
```

After the initial commit, validation automatically guards historical records against `HEAD`; use `--baseline REF` for another comparison. Read and report failures. Review new prose manually against the current committed decisions and all applicable corrections; the tools check structured facts, not arbitrary narrative meaning. Check the public artifact contains only generated manuscript pages, CSS and `.nojekyll`. Use `python3 web/serve.py` for a loopback-only local preview. Follow the root README's supported Markdown subset.

## Requested Git delivery

Commit or push only when explicitly instructed. Inspect `git status`, relevant diffs, intended remote and branch first. Run checks, stage only task files, and preserve unrelated changes. For a requested push, use the existing intended remote; stop on unexpected remote state, conflicts or failed checks and report the concrete problem. Do not force-push, create a repository or publish Pages without specific authorization. Pages additionally requires the documented explicit publication opt-in; do not enable it for a commit or push request alone.

Report changed files, author decisions or proposals added, validation and manual review outcomes, and any remaining uncertainty. When a commit exists, include a verified remote commit link if available; otherwise give its local hash. If no commit was requested, explicitly say no commit, push or publication occurred.
