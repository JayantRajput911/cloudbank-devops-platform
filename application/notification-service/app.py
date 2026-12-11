
from flask import Flask, jsonify, request
from datetime import datetime, timezone
from uuid import UUID, uuid4

import psycopg
from db import get_db_connection

app = Flask(__name__)


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


def serialize_notification(notification):
    return {
        "notification_id": str(
            notification["notification_id"]
        ),
        "account_id": notification["account_id"],
        "type": notification["type"],
        "message": notification["message"],
        "status": notification["status"],
        "created_at": notification["created_at"].isoformat()
    }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "CloudBank Notification Service",
        "version": "2.0.0",
        "status": "running"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "notification-service",
        "timestamp": current_timestamp()
    }), 200


@app.route("/ready", methods=["GET"])
def readiness():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT 1
                    FROM notification_service.notifications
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


@app.route("/notifications", methods=["POST"])
def create_notification():
    data = request.get_json(silent=True) or {}

    account_id = data.get("account_id")
    message = data.get("message")
    notification_type = data.get("type", "GENERAL")

    if (
        not isinstance(account_id, str)
        or not account_id.strip()
        or len(account_id.strip()) > 100
    ):
        return jsonify({
            "error": "Valid account_id is required"
        }), 400

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "error": "Valid message is required"
        }), 400

    if (
        not isinstance(notification_type, str)
        or not notification_type.strip()
        or len(notification_type.strip()) > 50
    ):
        return jsonify({
            "error": "Invalid notification type"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO notification_service.notifications
                    (
                        notification_id,
                        account_id,
                        type,
                        message
                    )
                VALUES (%s, %s, %s, %s)
                RETURNING *
            """, (
                uuid4(),
                account_id.strip(),
                notification_type.strip(),
                message.strip()
            ))

            notification = cur.fetchone()

    return jsonify({
        "message": "Notification created successfully",
        "notification": serialize_notification(notification)
    }), 201


@app.route("/notifications", methods=["GET"])
def get_notifications():
    account_id = request.args.get("account_id")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if account_id:
                cur.execute("""
                    SELECT *
                    FROM notification_service.notifications
                    WHERE account_id = %s
                    ORDER BY created_at DESC
                """, (account_id,))

            else:
                cur.execute("""
                    SELECT *
                    FROM notification_service.notifications
                    ORDER BY created_at DESC
                """)

            notifications = cur.fetchall()

    return jsonify({
        "notifications": [
            serialize_notification(notification)
            for notification in notifications
        ],
        "total": len(notifications)
    }), 200


@app.route("/notifications/<notification_id>", methods=["GET"])
def get_notification(notification_id):
    try:
        notification_uuid = UUID(notification_id)

    except ValueError:
        return jsonify({
            "error": "Invalid notification ID"
        }), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT *
                FROM notification_service.notifications
                WHERE notification_id = %s
            """, (notification_uuid,))

            notification = cur.fetchone()

    if notification is None:
        return jsonify({
            "error": "Notification not found"
        }), 404

    return jsonify(
        serialize_notification(notification)
    ), 200


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("Database operation failed")

    return jsonify({
        "error": "Database temporarily unavailable"
    }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=False)

