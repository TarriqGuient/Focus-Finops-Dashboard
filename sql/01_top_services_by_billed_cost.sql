-- 01 — Top services by billed cost (provider-agnostic FOCUS)
SELECT
    ProviderName,
    ServiceName,
    ServiceCategory,
    ROUND(SUM(BilledCost), 2) AS billed_usd,
    ROUND(SUM(BilledCost) * 100.0 / SUM(SUM(BilledCost)) OVER (), 1) AS pct_of_total
FROM focus
GROUP BY ProviderName, ServiceName, ServiceCategory
ORDER BY billed_usd DESC;
