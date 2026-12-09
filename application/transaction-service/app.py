
from flask import Flask, jsonify, request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import uuid

app = Flask(__name__)

# Temporary storage. PostgreSQL will replace this later.
accounts = {}
transactions = {}


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


def parse_amount(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount <= 0:
            return None
        return amount
    except (InvalidOperation, TypeError, ValueError):
        return None


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Transaction Service",
        "version": "1.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "transaction-service",
        "timestamp": current_timestamp()
    }), 200


@app.route("/accounts", methods=["POST"])
def create_account():
    data = request.get_json(silent=True) or {}
    account_id = data.get("account_id")

    if not account_id or not isinstance(account_id, str):
        return jsonify({"error": "Valid account_id is required"}), 400

    if account_id in accounts:
        return jsonify({"error": "Account already exists"}), 409

    accounts[account_id] = Decimal("0.00")

    return jsonify({
        "message": "Account registered",
        "account_id": account_id,
        "balance": "0.00"
    }), 201


@app.route("/accounts/<account_id>/balance", methods=["GET"])
def get_balance(account_id):
    if account_id not in accounts:
        return jsonify({"error": "Account not found"}), 404

    return jsonify({
        "account_id": account_id,
        "balance": str(accounts[account_id])
    }), 200


@app.route("/deposit", methods=["POST"])
def deposit():
    data = request.get_json(silent=True) or {}

    account_id = data.get("account_id")
    amount = parse_amount(data.get("amount"))

    if not account_id or account_id not in accounts:
        return jsonify({"error": "Account not found"}), 404

    if amount is None:
        return jsonify({"error": "Amount must be a positive number"}), 400

    accounts[account_id] += amount

    transaction_id = str(uuid.uuid4())

    transaction = {
        "transaction_id": transaction_id,
        "account_id": account_id,
        "type": "DEPOSIT",
        "amount": str(amount),
        "status": "SUCCESS",
        "created_at": current_timestamp()
    }

    transactions[transaction_id] = transaction

    return jsonify({
        "message": "Deposit successful",
        "transaction": transaction,
        "balance": str(accounts[account_id])
    }), 201


@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.get_json(silent=True) or {}

    account_id = data.get("account_id")
    amount = parse_amount(data.get("amount"))

    if not account_id or account_id not in accounts:
        return jsonify({"error": "Account not found"}), 404

    if amount is None:
        return jsonify({"error": "Amount must be a positive number"}), 400

    if accounts[account_id] < amount:
        return jsonify({"error": "Insufficient balance"}), 400

    accounts[account_id] -= amount

    transaction_id = str(uuid.uuid4())

    transaction = {
        "transaction_id": transaction_id,
        "account_id": account_id,
        "type": "WITHDRAWAL",
        "amount": str(amount),
        "status": "SUCCESS",
        "created_at": current_timestamp()
    }

    transactions[transaction_id] = transaction

    return jsonify({
        "message": "Withdrawal successful",
        "transaction": transaction,
        "balance": str(accounts[account_id])
    }), 201


@app.route("/transactions/<account_id>", methods=["GET"])
def get_transactions(account_id):
    if account_id not in accounts:
        return jsonify({"error": "Account not found"}), 404

    account_transactions = [
        transaction for transaction in transactions.values()
        if transaction["account_id"] == account_id
    ]

    return jsonify({
        "account_id": account_id,
        "transactions": account_transactions,
        "total": len(account_transactions)
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)

