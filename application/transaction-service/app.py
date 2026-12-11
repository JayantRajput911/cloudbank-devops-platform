
from flask import Flask, jsonify, request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from uuid import uuid4

import psycopg
from db import get_db_connection

app = Flask(__name__)


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


def parse_amount(value):
    try:
        amount = Decimal(str(value))

        if not amount.is_finite() or amount <= 0:
            return None

        if amount > Decimal("9999999999999.99"):
            return None

        if amount != amount.quantize(Decimal("0.01")):
            return None

        return amount.quantize(Decimal("0.01"))

    except (InvalidOperation, TypeError, ValueError):
        return None


def serialize_transaction(transaction):
    return {
        "transaction_id": str(transaction["transaction_id"]),
        "account_id": transaction["account_id"],
        "type": transaction["type"],
        "amount": str(transaction["amount"]),
        "status": transaction["status"],
        "created_at": transaction["created_at"].isoformat()
    }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Transaction Service",
        "version": "2.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "transaction-service",
        "timestamp": current_timestamp()
    }), 200


@app.route("/ready", methods=["GET"])
def readiness():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT 1
                    FROM transaction_service.accounts
                    LIMIT 1
                """)

                cur.execute("""
                    SELECT 1
                    FROM transaction_service.transactions
                    LIMIT 1
                """)

        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200

    except psycopg.Error:
        return jsonify({
            "status": "not ready",
            "database": "unavailable"
        }), 503


@app.route("/accounts", methods=["POST"])
def create_account():
    data = request.get_json(silent=True) or {}
    account_id = data.get("account_id")

    if (
        not isinstance(account_id, str)
        or not account_id.strip()
        or len(account_id.strip()) > 100
    ):
        return jsonify({
            "error": "Valid account_id is required"
        }), 400

    account_id = account_id.strip()

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO transaction_service.accounts
                    (account_id)
                VALUES (%s)
                ON CONFLICT (account_id) DO NOTHING
                RETURNING account_id, balance
            """, (account_id,))

            account = cur.fetchone()

    if account is None:
        return jsonify({
            "error": "Account already exists"
        }), 409

    return jsonify({
        "message": "Account registered",
        "account_id": account["account_id"],
        "balance": str(account["balance"])
    }), 201


@app.route("/accounts/<account_id>/balance", methods=["GET"])
def get_balance(account_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT account_id, balance
                FROM transaction_service.accounts
                WHERE account_id = %s
            """, (account_id,))

            account = cur.fetchone()

    if account is None:
        return jsonify({
            "error": "Account not found"
        }), 404

    return jsonify({
        "account_id": account["account_id"],
        "balance": str(account["balance"])
    }), 200


def process_transaction(transaction_type):
    data = request.get_json(silent=True) or {}

    account_id = data.get("account_id")
    amount = parse_amount(data.get("amount"))

    if not isinstance(account_id, str) or not account_id:
        return jsonify({
            "error": "Valid account_id is required"
        }), 400

    if amount is None:
        return jsonify({
            "error": "Invalid amount"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT balance
                FROM transaction_service.accounts
                WHERE account_id = %s
                FOR UPDATE
            """, (account_id,))

            account = cur.fetchone()

            if account is None:
                return jsonify({
                    "error": "Account not found"
                }), 404

            balance = account["balance"]

            if transaction_type == "WITHDRAWAL":
                if balance < amount:
                    return jsonify({
                        "error": "Insufficient balance"
                    }), 400

                new_balance = balance - amount

            else:
                new_balance = balance + amount

            if new_balance > Decimal("9999999999999.99"):
                return jsonify({
                    "error": "Balance limit exceeded"
                }), 400

            cur.execute("""
                UPDATE transaction_service.accounts
                SET balance = %s
                WHERE account_id = %s
            """, (new_balance, account_id))

            cur.execute("""
                INSERT INTO transaction_service.transactions
                    (
                        transaction_id,
                        account_id,
                        type,
                        amount
                    )
                VALUES (%s, %s, %s, %s)
                RETURNING *
            """, (
                uuid4(),
                account_id,
                transaction_type,
                amount
            ))

            transaction = cur.fetchone()

    message = (
        "Deposit successful"
        if transaction_type == "DEPOSIT"
        else "Withdrawal successful"
    )

    return jsonify({
        "message": message,
        "transaction": serialize_transaction(transaction),
        "balance": str(new_balance)
    }), 201


@app.route("/deposit", methods=["POST"])
def deposit():
    return process_transaction("DEPOSIT")


@app.route("/withdraw", methods=["POST"])
def withdraw():
    return process_transaction("WITHDRAWAL")


@app.route("/transactions/<account_id>", methods=["GET"])
def get_transactions(account_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT account_id
                FROM transaction_service.accounts
                WHERE account_id = %s
            """, (account_id,))

            if cur.fetchone() is None:
                return jsonify({
                    "error": "Account not found"
                }), 404

            cur.execute("""
                SELECT *
                FROM transaction_service.transactions
                WHERE account_id = %s
                ORDER BY created_at DESC
            """, (account_id,))

            transactions = cur.fetchall()

    return jsonify({
        "account_id": account_id,
        "transactions": [
            serialize_transaction(transaction)
            for transaction in transactions
        ],
        "total": len(transactions)
    }), 200


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("Database operation failed")

    return jsonify({
        "error": "Database temporarily unavailable"
    }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)

