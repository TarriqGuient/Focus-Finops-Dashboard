-- 05 — Waste candidates (flag list, NOT a deletion list)
-- Confirm with the Owner tag before stopping / deleting anything.
SELECT
    ProviderName,
    ServiceName,
    ResourceName,
    ResourceType,
    Tags,
    ROUND(BilledCost, 2) AS billed_usd,
    CASE
        WHEN ResourceName LIKE '%unattached%' THEN 'Unattached resource — verify, then delete'
        WHEN Tags LIKE '%Environment=dev%' THEN 'Dev resource running full month — verify, then stop / downsize'
        ELSE 'Review'
    END AS finding
FROM focus
WHERE ResourceName LIKE '%unattached%'
   OR Tags LIKE '%Environment=dev%'
ORDER BY billed_usd DESC;
