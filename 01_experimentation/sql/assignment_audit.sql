-- The planned roster maps each consecutive range of synthetic IDs to one
-- segment. For a live campaign use the frozen eligibility table instead.
WITH planned AS (
    SELECT stratum, first_id, last_id, (last_id-first_id+1)/2 AS expected
    FROM roster_ranges
), checks AS (
    SELECT p.stratum, p.expected,
           COUNT(CASE WHEN a.arm=0 THEN 1 END) AS standard,
           COUNT(CASE WHEN a.arm=1 THEN 1 END) AS trial,
           COUNT(DISTINCT a.customer_id) AS unique_ids,
           COUNT(a.customer_id) AS records
    FROM planned p
    LEFT JOIN assignment a ON a.stratum=p.stratum
         AND a.customer_id BETWEEN p.first_id AND p.last_id
    GROUP BY p.stratum, p.expected
)
SELECT * FROM checks ORDER BY stratum
