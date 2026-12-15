-- One clue partitions the dictionary into equivalence classes of answers.
-- score() is the duplicate-aware Python function registered with SQLite.
WITH buckets AS (
    SELECT score(:clue, word) AS pattern, count(*) AS size
    FROM dictionary
    GROUP BY 1
)
SELECT pattern FROM buckets
WHERE length(replace(pattern, 'b', '')) >= 2 AND size BETWEEN 3 AND 15
ORDER BY random() LIMIT 1;
