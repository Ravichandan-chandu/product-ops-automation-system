CREATE OR REPLACE TABLE clients_deduped AS
SELECT *
FROM (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY client_id ORDER BY onboarding_date ASC) AS rn
    FROM clients_raw
) t
WHERE rn = 1;

CREATE OR REPLACE TABLE clients_typed AS
SELECT
    client_id,
    client_name,
    region,
    platform,
    status,
    onboarding_date,
    account_manager,
    CASE
        WHEN mrr_eur = 'N/A' THEN NULL
        ELSE CAST(mrr_eur AS FLOAT)
    END AS mrr_eur,
    email
FROM clients_deduped;

CREATE OR REPLACE TABLE clients_clean AS
SELECT
    client_id,
    client_name,
    region,
    platform,
    status,
    CAST(onboarding_date AS DATE) AS onboarding_date,
    account_manager,
    mrr_eur,
    COALESCE(email, 'unknown@liveramp.com') AS email
FROM clients_typed
WHERE mrr_eur IS NOT NULL;