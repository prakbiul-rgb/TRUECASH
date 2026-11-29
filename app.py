import os
import hmac
import hashlib
import json
from urllib.parse import parse_qsl
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")


def verify_telegram_data(init_data):
    if not BOT_TOKEN or not init_data:
        return None

    try:
        data = dict(parse_qsl(init_data, strict_parsing=True))
        received_hash = data.pop("hash")

        check_string = "\n".join(
            f"{key}={value}" for key, value in sorted(data.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            check_string.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            return None

        return json.loads(data["user"])

    except (ValueError, KeyError, TypeError):
        return None


@app.route("/")
def home():
    return send_file("index.html")


@app.route("/health")
def health():
    return "TRUECASH SERVER IS RUNNING!"


@app.route("/api/register", methods=["POST"])
def register():
    body = request.get_json(silent=True) or {}
    user = verify_telegram_data(body.get("initData", ""))

    if not user:
        return jsonify({
            "success": False,
            "message": "Telegram verification failed"
        }), 401

    return jsonify({
        "success": True,
        "message": "Telegram account verified",
        "user": {
            "id": user.get("id"),
            "first_name": user.get("first_name"),
            "username": user.get("username")
        }
    })


if __name__ == "__main__":
    print("TRUECASH SERVER STARTING...")
    app.run(host="0.0.0.0", port=5000)
