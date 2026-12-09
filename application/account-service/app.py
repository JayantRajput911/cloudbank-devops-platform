
from flask import Flask, jsonify, request
from datetime import datetime, timezone
import uuid

app = Flask(__name__)

# In-memory storage for our initial development version.
# We will replace this with PostgreSQL in the next stage.
accounts = {}


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Account Service",
        "version": "1.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "account-service",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@app.route("/accounts", methods=["POST"])
def create_account():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")

    if not name or not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Valid name is required"}), 400

    if not email or not isinstance(email, str) or "@" not in email:
        return jsonify({"error": "Valid email is required"}), 400

    account_id = str(uuid.uuid4())

    account = {
        "account_id": account_id,
        "name": name.strip(),
        "email": email.strip(),
        "balance": 0.0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    accounts[account_id] = account

    return jsonify({
        "message": "Account created successfully",
        "account": account
    }), 201


@app.route("/accounts", methods=["GET"])
def get_accounts():
    return jsonify({
        "accounts": list(accounts.values()),
        "total": len(accounts)
    }), 200


@app.route("/accounts/<account_id>", methods=["GET"])
def get_account(account_id):
    account = accounts.get(account_id)

    if account is None:
        return jsonify({"error": "Account not found"}), 404

    return jsonify(account), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)

