WITH subjects AS (SELECT id,'character' kind FROM characters UNION ALL SELECT id,'couple' FROM couples)
SELECT s.id, r.attribute FROM subjects s JOIN requirements r USING(kind)
WHERE NOT EXISTS (SELECT 1 FROM active_decisions d WHERE d.subject=s.id AND d.attribute=r.attribute
AND (d.effective_from IS NULL OR d.effective_from<=:at) AND (d.effective_to IS NULL OR d.effective_to>=:at))
ORDER BY s.id,r.attribute;
