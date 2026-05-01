-- name: null_checks
SELECT
    'email' AS column_name,
    SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS null_pct
FROM clients_clean;

-- name: duplicate_check
SELECT COUNT(*) - COUNT(DISTINCT client_id) AS duplicate_count
FROM clients_clean;

-- name: quality_score
SELECT 100 - (
    (SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) +
    (SUM(CASE WHEN mrr_eur IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*))
) / 2 AS data_quality_score
FROM clients_clean;