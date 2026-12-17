-- :decision is the decision being reconsidered. Include transitive dependents.
WITH RECURSIVE affected(id) AS (SELECT id FROM decisions WHERE id=:decision UNION SELECT dep.decision_id FROM dependencies dep JOIN affected a ON dep.depends_on=a.id)
SELECT d.* FROM decisions d JOIN affected a USING(id) ORDER BY d.id;
