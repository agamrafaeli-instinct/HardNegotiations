SELECT a.id AS first_decision,b.id AS second_decision,a.subject,a.attribute
FROM active_decisions a JOIN active_decisions b
ON a.id<b.id AND a.subject=b.subject AND a.attribute=b.attribute AND a.value<>b.value
AND COALESCE(a.effective_from,'0001-01-01')<=COALESCE(b.effective_to,'9999-12-31')
AND COALESCE(b.effective_from,'0001-01-01')<=COALESCE(a.effective_to,'9999-12-31');
