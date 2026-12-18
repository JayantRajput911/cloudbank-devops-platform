CREATE ROLE account_app LOGIN;
CREATE ROLE transaction_app LOGIN;
CREATE ROLE notification_app LOGIN;

GRANT CONNECT ON DATABASE cloudbank
TO account_app, transaction_app, notification_app;

-- Account service

GRANT USAGE ON SCHEMA account_service TO account_app;

GRANT SELECT, INSERT
ON account_service.accounts TO account_app;

-- Transaction service

GRANT USAGE ON SCHEMA transaction_service TO transaction_app;

GRANT SELECT, INSERT, UPDATE
ON transaction_service.accounts TO transaction_app;

GRANT SELECT, INSERT
ON transaction_service.transactions TO transaction_app;

-- Notification service

GRANT USAGE ON SCHEMA notification_service TO notification_app;

GRANT SELECT, INSERT
ON notification_service.notifications TO notification_app;
