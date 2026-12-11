
BEGIN;

CREATE TABLE IF NOT EXISTS notification_service.notifications (
    notification_id UUID PRIMARY KEY,
    account_id VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL DEFAULT 'GENERAL',
    message TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'CREATED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_notifications_account_id
ON notification_service.notifications(account_id);

COMMIT;

