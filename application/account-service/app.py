
from flask import Flask, jsonify, request
from datetime import datetime, timezone
from uuid import UUID, uuid4

import psycopg
from db import get_db_connection

app = Flask(__name__)


def serialize_account(account):
    return {
        "account_id": str(account["account_id"]),
        "name": account["name"],
        "email": account["email"],
        "balance": float(account["balance"]),
        "created_at": account["created_at"].isoformat()
    }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Account Service",
        "version": "2.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "account-service",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@app.route("/ready", methods=["GET"])
def readiness():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM account_service.accounts LIMIT 1"
                )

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

    name = data.get("name")
    email = data.get("email")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Valid name is required"}), 400

    if not isinstance(email, str) or "@" not in email:
        return jsonify({"error": "Valid email is required"}), 400

    if len(name.strip()) > 150 or len(email.strip()) > 255:
        return jsonify({"error": "Name or email too long"}), 400

    account_id = uuid4()

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO account_service.accounts
                    (account_id, name, email)
                VALUES (%s, %s, %s)
                RETURNING *
            """, (account_id, name.strip(), email.strip()))

            account = cur.fetchone()

    return jsonify({
        "message": "Account created successfully",
        "account": serialize_account(account)
    }), 201


@app.route("/accounts", methods=["GET"])
def get_accounts():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT *
                FROM account_service.accounts
                ORDER BY created_at DESC
            """)

            accounts = cur.fetchall()

    return jsonify({
        "accounts": [
            serialize_account(account)
            for account in accounts
        ],
        "total": len(accounts)
    }), 200


@app.route("/accounts/<account_id>", methods=["GET"])
def get_account(account_id):
    try:
        account_uuid = UUID(account_id)
    except ValueError:
        return jsonify({"error": "Invalid account ID"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT *
                FROM account_service.accounts
                WHERE account_id = %s
            """, (account_uuid,))

            account = cur.fetchone()

    if account is None:
        return jsonify({"error": "Account not found"}), 404

    return jsonify(serialize_account(account)), 200


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("Database operation failed")

    return jsonify({
        "error": "Database temporarily unavailable"
    }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)

