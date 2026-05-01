-- name: active_clients
SELECT
    COUNT(*) AS total_clients,
    SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active_clients,
    ROUND(100.0 * SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS active_client_pct
FROM clients_clean;

-- name: churn_rate
SELECT
    ROUND(100.0 * SUM(CASE WHEN status = 'churned' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS churn_rate_pct
FROM clients_clean;

-- name: mrr_by_region
SELECT
    region,
    COUNT(*) AS client_count,
    ROUND(SUM(COALESCE(mrr_eur, 0)), 2) AS total_mrr_eur,
    ROUND(AVG(mrr_eur), 2) AS avg_mrr_eur
FROM clients_clean
GROUP BY region
ORDER BY total_mrr_eur DESC;

-- name: platform_distribution
SELECT
    platform,
    COUNT(*) AS client_count,
    ROUND(100.0 * COUNT(*) / NULLIF(SUM(COUNT(*)) OVER (), 0), 2) AS pct
FROM clients_clean
GROUP BY platform
ORDER BY client_count DESC;