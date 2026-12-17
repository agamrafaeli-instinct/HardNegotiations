-- :at is an ISO date; range endpoints are inclusive.
SELECT c.id, COALESCE(json_extract(d.value,'$'), 'UNDECIDED') AS profession,
 d.id AS decision_id, d.effective_from, d.effective_to
FROM characters c LEFT JOIN active_decisions d ON d.subject=c.id AND d.attribute='profession'
AND (d.effective_from IS NULL OR d.effective_from<=:at)
AND (d.effective_to IS NULL OR d.effective_to>=:at)
ORDER BY c.id;
