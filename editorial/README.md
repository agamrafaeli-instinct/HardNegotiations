# Editorial source of truth

## Source files and generated layer

`data/characters.json` contains the sixteen stable identities M01–M08 and F01–F08, with husband/wife roles. `data/couples.json` associates each C01–C08 with its M/F pair of matching number. These are ID allocations, not invented personal details. Keep names, professions, ages, histories and protagonist flags in independent decision records. Missing values mean undecided, never an invitation to invent facts.

`data/decisions.json` is the append-only decision register. `data/corrections.json` is the cumulative **Correction Ledger**, initialized with binding correction HN-001. `data/requirements.json` lists the development attributes checked by the `missing` report; extend it deliberately as the project develops. It describes editorial completeness, not canon.

`schemas/editorial.schema.json` is a JSON Schema 2020-12 description of the assembled source object, whose keys correspond to the five JSON file stems. `tools/schema_check.py` implements the schema keywords this project uses without dependencies; it rejects unsupported schema keywords. If expanding the schema, expand and test that checker or adopt a full JSON Schema implementation. Source validation runs before semantic validation and database generation.

`schema.sql` defines the generated SQLite tables, foreign keys and temporal canon views. Source records remain the authority. The SQLite file is ignored and rebuilt, with JSON values canonicalized to avoid object-key-order conflicts. Do not commit SQLite files or maintain competing prose copies of decisions or corrections.

## Independent decisions

Every decision contains:

| Field | Meaning |
| --- | --- |
| `id` | Unique permanent uppercase identifier, e.g. D001. Never recycle it. |
| `subject` | Character ID, couple ID, or `book`, `retreat`, `husbands`, `wives`. |
| `attribute` | One independently decidable fact, such as `profession`. |
| `value` | JSON value; use `null` only for `undecided`. |
| `status` | `undecided`, `proposed`, `committed`, `rejected`, or `superseded`. |
| `provenance` | `{ "kind": "author" or "ai" or "research", "source": "precise attribution" }`. |
| `effective_from`, `effective_to` | Inclusive fictional ISO dates (`YYYY-MM-DD`), or `null` for an open bound. |
| `supersedes` | Prior decision ID or `null`; predecessor must share subject and attribute. |
| `depends_on` | Decision IDs whose changes would require reconsideration of this record. |

Keep authorial approval distinct from fictional time. `effective_*` describes when a fact holds **in the story**, not when the author approved it. Use provenance to identify the instruction, conversation, research source or approval. A committed fact requires `kind: author` with a concrete author source. Agents may only use that attribution for facts the author actually established; changing a label is not authorization.

An AI suggestion starts as `proposed` with `kind: ai`. To accept, reject, correct or retract an existing record, append a new record with a new ID and `supersedes` pointing to the old record. Do not edit the old record's value or status. An author-approved acceptance uses `committed` and the explicit approval as provenance. A `null` committed value is invalid. An `undecided` successor can record reopened uncertainty, but does not withdraw existing committed canon. Ask the author for a concrete replacement assertion when changing committed canon. If the book needs explicit retraction semantics later, add and test them before using them.

Only **committed** successors suppress committed predecessors, and only over the successor's effective interval. Proposed, undecided, rejected and superseded records are historical/non-canon records. Their status does not silently alter existing committed canon. A record's originally committed status stays intact when a successor replaces it; the temporal views derive current applicability. `superseded` is available for explicitly imported historical records but is not set by mutating existing records.

For an ordinary career transition, use nonoverlapping effective periods; no supersession is needed if both facts remain true in their respective periods. When revising an earlier assertion, a successor overrides it only where their intervals overlap. Earlier canon remains in force outside that overlap, including through transitive successor chains. If a correction changes interval boundaries, explicitly supersede the old assertion over every span that needs replacement. Do not interpret an open-ended fact as evidence of a specific date.

Two active committed values for the same subject and attribute cannot differ during overlapping periods. Use one structured value for genuinely simultaneous roles instead of contradictory competing assertions. `active_decisions` and `active_corrections` expose nonoverlapping fragments of each record's surviving period; a source ID can consequently appear in more than one result row. The raw tables preserve all original records and periods.

## Initial canon and remaining decisions

The independent initial decisions preserve the title, historical period (October 2002–October 2027), self-organized retreat attended by the husbands, husbands' age range and professional context, sectors, minimum female protagonist share, marriage-negotiation themes, and eight Israeli couples. Their authoritative values and provenance are in `data/decisions.json`. The retreat's 2030 year is author-proposed rather than committed because it is provisional. Individual character details and each couple's finances remain unassigned.

The age range is stored as `husbands.age_range_at_retreat`. Record individual retreat ages under `age_at_retreat`, not timeless `age`; date-specific birth information belongs in `birth_date`. The checker compares committed male ages and `career_sector` values against applicable group limits. It checks `protagonist` boolean flags against the female fraction at each snapshot, rejecting a partial cast only if even its best possible completion cannot satisfy the quota. Unfinished flags appear in the `missing` report; no women or men are automatically designated protagonists.

## Correction Ledger

Each correction has a permanent ID, exact author statement, status, provenance, fictional effective bounds and `supersedes`. Its `subjects` specify affected entities; `forbids` contains an attribute and JSON value pattern. Preserve the complete cumulative ledger. Change a binding correction only through an explicitly author-approved successor.

HN-001 applies to all eight couples throughout the timeline. For structured financing facts use `property_refinance_for_husband_startup`, with a JSON value containing `amount` (number, in shekels) and `currency` (`ILS`). The validator matches correction object patterns as subsets, so adding another key cannot evade a correction. Equality and overlap are tested against active committed decisions. Store a permitted alternative as its own clearly attributed decision, never by rewriting the correction.

Automated rules do not scan narrative meaning. For example, an indirect financing arrangement in prose or a nested fact in a general financial summary needs manual inspection against HN-001. Do not claim that a passing validator proves manuscript canon compliance. Proposals may be recorded for discussion even if they conflict; they do not become canon. Call out such conflicts and normally record the author's rejection rather than quietly accepting them.

## Reports and plot changes

See the root README for commands. SQL templates expose profession and financial snapshots, missing decisions, conflicting commitments, and transitive impact. Use ISO dates to avoid guessing what “at that time” means. Report undecided cells visibly and include decision IDs so an author can trace every established value.

Before changing a plot point, inspect its decision, `impact`, linked decisions, relevant subjects and periods, and applicable corrections. Search `src/` manually for affected passages. An empty impact result means no recorded dependency edges, not proof of no literary consequences. Add `depends_on` when recording a genuinely dependent assertion. Dependencies are decision references, not literary text.

Put optional reports under `generated/` (ignored). Put research and evidence under `editorial/`, with provenance and any privacy constraints; no research files are initialized because none were supplied. Keep all literary prose exclusively in `src/`.
