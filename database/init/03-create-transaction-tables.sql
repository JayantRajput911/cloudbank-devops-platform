
BEGIN;

CREATE TABLE IF NOT EXISTS transaction_service.accounts (
    account_id VARCHAR(100) PRIMARY KEY,
    balance NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT non_negative_balance
        CHECK (balance >= 0)
);

CREATE TABLE IF NOT EXISTS transaction_service.transactions (
    transaction_id UUID PRIMARY KEY,
    account_id VARCHAR(100) NOT NULL,
    type VARCHAR(20) NOT NULL,
    amount NUMERIC(15, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_account
        FOREIGN KEY (account_id)
        REFERENCES transaction_service.accounts(account_id),

    CONSTRAINT positive_amount
        CHECK (amount > 0),

    CONSTRAINT valid_transaction_type
        CHECK (type IN ('DEPOSIT', 'WITHDRAWAL'))
);

CREATE INDEX IF NOT EXISTS idx_transactions_account_id
ON transaction_service.transactions(account_id);

COMMIT;

