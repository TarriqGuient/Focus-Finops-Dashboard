-- 04 — Commitment coverage: what's on-demand that shouldn't be
SELECT
    ProviderName,
    ServiceName,
    ResourceName,
    PricingCategory,
    ROUND(SUM(BilledCost), 2) AS billed_usd,
    CASE
        WHEN PricingCategory = 'Standard' AND SUM(BilledCost) > 1000
        THEN 'CANDIDATE — steady on-demand spend, check 30-day utilization before committing'
        WHEN PricingCategory = 'Committed' THEN 'Covered'
        ELSE 'ok'
    END AS finding
FROM focus
WHERE ServiceCategory = 'Compute'
GROUP BY ProviderName, ServiceName, ResourceName, PricingCategory
ORDER BY billed_usd DESC;
