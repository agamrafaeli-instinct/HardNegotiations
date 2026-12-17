PRAGMA foreign_keys = ON;
CREATE TABLE characters(id TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('husband','wife')));
CREATE TABLE couples(id TEXT PRIMARY KEY);
CREATE TABLE members(couple_id TEXT REFERENCES couples(id), character_id TEXT UNIQUE REFERENCES characters(id), PRIMARY KEY(couple_id,character_id));
CREATE TABLE decisions(
 id TEXT PRIMARY KEY, subject TEXT NOT NULL, attribute TEXT NOT NULL, value TEXT NOT NULL CHECK(json_valid(value)),
 status TEXT NOT NULL CHECK(status IN ('undecided','proposed','committed','rejected','superseded')),
 provenance TEXT NOT NULL CHECK(json_valid(provenance)), effective_from TEXT, effective_to TEXT,
 supersedes TEXT REFERENCES decisions(id));
CREATE TABLE dependencies(decision_id TEXT REFERENCES decisions(id), depends_on TEXT REFERENCES decisions(id), PRIMARY KEY(decision_id,depends_on));
CREATE TABLE corrections(id TEXT PRIMARY KEY, statement TEXT NOT NULL, status TEXT NOT NULL, provenance TEXT NOT NULL, effective_from TEXT, effective_to TEXT, supersedes TEXT REFERENCES corrections(id), rule TEXT NOT NULL CHECK(json_valid(rule)));
CREATE TABLE correction_subjects(correction_id TEXT REFERENCES corrections(id), subject TEXT NOT NULL, PRIMARY KEY(correction_id,subject));
CREATE TABLE requirements(kind TEXT, attribute TEXT, PRIMARY KEY(kind,attribute));
-- Canon is evaluated in fictional time. A committed successor replaces its
-- ancestors only for the successor's effective interval; proposed/rejected
-- descendants do not suppress canon. Intervals are inclusive in the public
-- views and half-open Julian days internally, avoiding date-overflow at 9999.
CREATE VIEW active_canon_periods AS
WITH RECURSIVE
records(kind,id,status,effective_from,effective_to,supersedes) AS (
 SELECT 'decision',id,status,effective_from,effective_to,supersedes FROM decisions
 UNION ALL
 SELECT 'correction',id,status,effective_from,effective_to,supersedes FROM corrections
),
ancestry(kind,descendant,ancestor) AS (
 SELECT kind,id,supersedes FROM records WHERE supersedes IS NOT NULL
 UNION
 SELECT a.kind,a.descendant,r.supersedes
 FROM ancestry a JOIN records r ON r.kind=a.kind AND r.id=a.ancestor
 WHERE r.supersedes IS NOT NULL
),
committed AS (
 SELECT *,
 COALESCE(julianday(effective_from),julianday('0001-01-01')) AS start_day,
 COALESCE(julianday(effective_to),julianday('9999-12-31'))+1 AS end_day
 FROM records WHERE status='committed'
),
blockers AS (
 SELECT base.kind,base.id,
 MAX(base.start_day,new.start_day) AS start_day,
 MIN(base.end_day,new.end_day) AS end_day
 FROM committed base JOIN ancestry a ON a.kind=base.kind AND a.ancestor=base.id
 JOIN committed new ON new.kind=a.kind AND new.id=a.descendant
 WHERE base.start_day<new.end_day AND new.start_day<base.end_day
),
cuts(kind,id,day) AS (
 SELECT kind,id,start_day FROM committed
 UNION SELECT kind,id,end_day FROM committed
 UNION SELECT kind,id,start_day FROM blockers
 UNION SELECT kind,id,end_day FROM blockers
),
segments AS (
 SELECT kind,id,day AS start_day,
 LEAD(day) OVER (PARTITION BY kind,id ORDER BY day) AS end_day FROM cuts
)
SELECT s.kind,s.id,
 CASE WHEN base.effective_from IS NULL AND s.start_day=julianday('0001-01-01')
 THEN NULL ELSE date(s.start_day) END AS effective_from,
 CASE WHEN base.effective_to IS NULL AND s.end_day=julianday('9999-12-31')+1
 THEN NULL ELSE date(s.end_day-1) END AS effective_to
FROM segments s JOIN committed base ON base.kind=s.kind AND base.id=s.id
WHERE s.end_day>s.start_day AND NOT EXISTS (
 SELECT 1 FROM blockers b WHERE b.kind=s.kind AND b.id=s.id
 AND b.start_day<=s.start_day AND s.start_day<b.end_day
);

CREATE VIEW active_decisions AS
 SELECT d.id,d.subject,d.attribute,d.value,d.status,d.provenance,
 p.effective_from,p.effective_to,d.supersedes
 FROM decisions d JOIN active_canon_periods p ON p.kind='decision' AND p.id=d.id;

CREATE VIEW active_corrections AS
 SELECT c.id,c.statement,c.status,c.provenance,p.effective_from,p.effective_to,
 c.supersedes,c.rule
 FROM corrections c JOIN active_canon_periods p ON p.kind='correction' AND p.id=c.id;
