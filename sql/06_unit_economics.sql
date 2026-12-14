-- 06 — Unit economics: cost per environment and per workload
-- v1 stops at cost-per-workload: the sample has no business denominator
-- (orders, users, GB processed). Add that denominator in a real engagement.
SELECT
    split_part(split_part(Tags, 'Environment=', 2), ';', 1) AS environment,
    ResourceName AS workload,
    ROUND(SUM(BilledCost), 2) AS billed_usd,
    ROUND(SUM(BilledCost) * 100.0 / SUM(SUM(BilledCost)) OVER (), 1) AS pct_of_total
FROM focus
GROUP BY environment, workload
ORDER BY billed_usd DESC;
