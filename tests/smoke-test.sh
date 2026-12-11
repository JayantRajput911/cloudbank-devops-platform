
#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"
BASE_URL="${BASE_URL%/}"

PASSED=0
FAILED=0

RESPONSE_FILE=$(mktemp)

trap 'rm -f "$RESPONSE_FILE"' EXIT

RUN_ID=$(date +%s%N)

pass() {
    printf '[PASS] %s\n' "$1"
    PASSED=$((PASSED + 1))
}

fail() {
    printf '[FAIL] %s\n' "$1" >&2
    FAILED=$((FAILED + 1))
}

summary() {
    echo
    echo "======================================"
    echo "       CloudBank Test Summary"
    echo "======================================"
    echo "Passed: $PASSED"
    echo "Failed: $FAILED"
    echo "Total:  $((PASSED + FAILED))"
    echo "======================================"
}

abort_tests() {
    summary
    exit 1
}

check_http() {
    local name="$1"
    local method="$2"
    local path="$3"
    local expected="$4"
    local payload="${5:-}"
    local actual

    local -a args=(
        -sS
        --connect-timeout 5
        --max-time 15
        -o "$RESPONSE_FILE"
        -w "%{http_code}"
        -X "$method"
    )

    if [[ -n "$payload" ]]; then
        args+=(
            -H "Content-Type: application/json"
            -d "$payload"
        )
    fi

    if ! actual=$(curl "${args[@]}" "${BASE_URL}${path}"); then
        fail "$name - connection failed"
        return 1
    fi

    if [[ "$actual" == "$expected" ]]; then
        pass "$name - HTTP $actual"
    else
        fail "$name - expected $expected, received $actual"
        cat "$RESPONSE_FILE" >&2
        echo >&2
        return 1
    fi
}

assert_json() {
    local name="$1"
    local expression="$2"

    if jq -e "$expression" "$RESPONSE_FILE" > /dev/null; then
        pass "$name"
    else
        fail "$name"
        cat "$RESPONSE_FILE" >&2
        echo >&2
        return 1
    fi
}

echo "======================================"
echo "       CloudBank Smoke Tests"
echo "======================================"
echo "Target: $BASE_URL"
echo "Run ID: $RUN_ID"
echo

# Verify required commands

for cmd in curl jq
do
    if ! command -v "$cmd" > /dev/null; then
        echo "Required command not found: $cmd" >&2
        exit 1
    fi
done

# Gateway health check

check_http "Nginx gateway health" \
    GET "/health" 200 || true

# Microservice health and readiness

for service in account transaction notification
do
    check_http "$service liveness" \
        GET "/$service/health" 200 || true

    check_http "$service readiness" \
        GET "/$service/ready" 200 || true
done

if [[ "$FAILED" -gt 0 ]]; then
    abort_tests
fi

# Create account

ACCOUNT_PAYLOAD=$(jq -n \
    --arg name "Smoke Test $RUN_ID" \
    --arg email "smoke-$RUN_ID@example.com" \
    '{name: $name, email: $email}')

check_http "Create account" \
    POST "/account/accounts" 201 \
    "$ACCOUNT_PAYLOAD" || abort_tests

if ! ACCOUNT_ID=$(jq -er \
    '.account.account_id | strings | select(length > 0)' \
    "$RESPONSE_FILE"); then

    fail "Extract account ID"
    abort_tests
fi

check_http "Retrieve account" \
    GET "/account/accounts/$ACCOUNT_ID" 200 \
    || abort_tests

# Register account with Transaction Service

TRANSACTION_PAYLOAD=$(jq -n \
    --arg id "$ACCOUNT_ID" \
    '{account_id: $id}')

check_http "Register transaction account" \
    POST "/transaction/accounts" 201 \
    "$TRANSACTION_PAYLOAD" || abort_tests

# Deposit money

DEPOSIT_PAYLOAD=$(jq -n \
    --arg id "$ACCOUNT_ID" \
    '{account_id: $id, amount: 5000}')

check_http "Deposit money" \
    POST "/transaction/deposit" 201 \
    "$DEPOSIT_PAYLOAD" || abort_tests

# Withdraw money

WITHDRAW_PAYLOAD=$(jq -n \
    --arg id "$ACCOUNT_ID" \
    '{account_id: $id, amount: 1500}')

check_http "Withdraw money" \
    POST "/transaction/withdraw" 201 \
    "$WITHDRAW_PAYLOAD" || abort_tests

# Verify account balance

check_http "Retrieve account balance" \
    GET "/transaction/accounts/$ACCOUNT_ID/balance" 200 \
    || abort_tests

assert_json "Verify balance is 3500.00" \
    '.balance == "3500.00"' || abort_tests

# Verify insufficient balance protection

INVALID_WITHDRAW_PAYLOAD=$(jq -n \
    --arg id "$ACCOUNT_ID" \
    '{account_id: $id, amount: 10000}')

check_http "Reject excessive withdrawal" \
    POST "/transaction/withdraw" 400 \
    "$INVALID_WITHDRAW_PAYLOAD" || abort_tests

assert_json "Verify insufficient balance error" \
    '.error == "Insufficient balance"' || abort_tests

# Verify transaction history

check_http "Retrieve transaction history" \
    GET "/transaction/transactions/$ACCOUNT_ID" 200 \
    || abort_tests

assert_json "Verify two successful transactions" \
    '.total == 2' || abort_tests

# Create notification

NOTIFICATION_PAYLOAD=$(jq -n \
    --arg id "$ACCOUNT_ID" \
    '{
        account_id: $id,
        type: "TRANSACTION",
        message: "CloudBank smoke test completed"
    }')

check_http "Create notification" \
    POST "/notification/notifications" 201 \
    "$NOTIFICATION_PAYLOAD" || abort_tests

if ! NOTIFICATION_ID=$(jq -er \
    '.notification.notification_id | strings | select(length > 0)' \
    "$RESPONSE_FILE"); then

    fail "Extract notification ID"
    abort_tests
fi

check_http "Retrieve notification" \
    GET "/notification/notifications/$NOTIFICATION_ID" 200 \
    || abort_tests

# Final test summary

summary

if [[ "$FAILED" -gt 0 ]]; then
    echo "Smoke tests FAILED."
    exit 1
fi

echo "All smoke tests PASSED."
exit 0

