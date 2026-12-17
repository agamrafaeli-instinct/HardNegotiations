SELECT c.id, COALESCE(json_extract(d.value,'$'), 'UNDECIDED') AS financial_circumstances, d.id AS decision_id
FROM couples c LEFT JOIN active_decisions d ON d.subject=c.id AND d.attribute='financial_circumstances'
AND (d.effective_from IS NULL OR d.effective_from<=:at)
AND (d.effective_to IS NULL OR d.effective_to>=:at)
ORDER BY c.id;
