-- 02 — Month-over-month variance by service
-- Requires two BillingPeriodStart months in `focus` (v1.1 adds Oct 2026).
-- Flags any service moving >20% MoM OR >$500.
WITH monthly AS (
    SELECT
        ServiceName,
        DATE_TRUNC('month', CAST(BillingPeriodStart AS DATE)) AS month,
        SUM(BilledCost) AS billed_usd
    FROM focus
    GROUP BY ServiceName, month
),
with_prev AS (
    SELECT
        ServiceName,
        month,
        billed_usd,
        LAG(billed_usd) OVER (PARTITION BY ServiceName ORDER BY month) AS prev_usd
    FROM monthly
)
SELECT
    ServiceName,
    prev_usd,
    billed_usd,
    ROUND(billed_usd - prev_usd, 2) AS change_usd,
    ROUND((billed_usd - prev_usd) * 100.0 / NULLIF(prev_usd, 0), 1) AS change_pct,
    CASE
        WHEN ABS(billed_usd - prev_usd) > 500 OR ABS((billed_usd - prev_usd) / NULLIF(prev_usd, 0)) > 0.20
        THEN 'REVIEW' ELSE 'ok'
    END AS flag
FROM with_prev
WHERE prev_usd IS NOT NULL
ORDER BY ABS(billed_usd - prev_usd) DESC;
