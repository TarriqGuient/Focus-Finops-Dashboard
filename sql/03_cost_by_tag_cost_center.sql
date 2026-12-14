-- 03 — Cost by tag / cost center (chargeback-ready)
-- Tags are stored as: Environment=prod;CostCenter=eng;Owner=platform
-- DuckDB: split Tags on ';' then on '='. Athena: use split() similarly.
SELECT
    split_part(split_part(Tags, 'CostCenter=', 2), ';', 1) AS cost_center,
    split_part(split_part(Tags, 'Environment=', 2), ';', 1) AS environment,
    ROUND(SUM(BilledCost), 2) AS billed_usd,
    COUNT(*) AS line_items
FROM focus
GROUP BY cost_center, environment
ORDER BY billed_usd DESC;
