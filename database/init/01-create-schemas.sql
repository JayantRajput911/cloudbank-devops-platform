
-- Create a dedicated schema for each microservice.

CREATE SCHEMA IF NOT EXISTS account_service;

CREATE SCHEMA IF NOT EXISTS transaction_service;

CREATE SCHEMA IF NOT EXISTS notification_service;

-- Display the schemas created.
SELECT schema_name
FROM information_schema.schemata
WHERE schema_name IN (
    'account_service',
    'transaction_service',
    'notification_service'
)
ORDER BY schema_name;

