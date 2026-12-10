"""
Task 2: Rate Limiter Mini (Flask version)
"""

from flask import Flask, request, jsonify
import time
from collections import defaultdict

app = Flask(__name__)

MAX_REQUESTS = 5
WINDOW_SECONDS = 60
request_log = defaultdict(list)


@app.route("/data")
def get_data():
    user_id = request.headers.get("X-User-ID") or request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Provide X-User-ID header or user_id query param"}), 400

    now = time.time()
    # Clean expired timestamps
    request_log[user_id] = [ts for ts in request_log[user_id] if now - ts < WINDOW_SECONDS]

    if len(request_log[user_id]) >= MAX_REQUESTS:
        return "Too Many Requests: Try again later.", 429

    request_log[user_id].append(now)
    remaining = MAX_REQUESTS - len(request_log[user_id])

    return jsonify({
        "message": "Here is your data!",
        "user_id": user_id,
        "requests_remaining": remaining
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
