from flask import Flask, jsonify, request
from datetime import datetime, timezone
import uuid

app = Flask(__name__)

# Temporary in-memory notification storage.
# We will introduce persistent storage later.
notifications = []


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Notification Service",
        "version": "1.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "notification-service",
        "timestamp": current_timestamp()
    }), 200


@app.route("/notifications", methods=["POST"])
def create_notification():
    data = request.get_json(silent=True) or {}

    account_id = data.get("account_id")
    message = data.get("message")
    notification_type = data.get("type", "GENERAL")

    if not isinstance(account_id, str) or not account_id.strip():
        return jsonify({"error": "Valid account_id is required"}), 400

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Valid message is required"}), 400

    notification = {
        "notification_id": str(uuid.uuid4()),
        "account_id": account_id.strip(),
        "type": notification_type,
        "message": message.strip(),
        "status": "CREATED",
        "created_at": current_timestamp()
    }

    notifications.append(notification)

    return jsonify({
        "message": "Notification created successfully",
        "notification": notification
    }), 201


@app.route("/notifications", methods=["GET"])
def get_notifications():
    account_id = request.args.get("account_id")

    results = notifications

    if account_id:
        results = [
            notification for notification in notifications
            if notification["account_id"] == account_id
        ]

    return jsonify({
        "notifications": results,
        "total": len(results)
    }), 200


@app.route("/notifications/<notification_id>", methods=["GET"])
def get_notification(notification_id):
    for notification in notifications:
        if notification["notification_id"] == notification_id:
            return jsonify(notification), 200

    return jsonify({"error": "Notification not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=False)
