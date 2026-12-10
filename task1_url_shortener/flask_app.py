"""
Task 1: URL Shortener Lite (Flask version)
Recommended for submission if Flask is available in your environment.
"""

from flask import Flask, request, jsonify, redirect
import string

app = Flask(__name__)

# In-memory dictionary
url_store = {}
counter = 0
BASE62 = string.digits + string.ascii_letters


def encode_base62(num: int) -> str:
    """Generate short ID using Base62 encoding."""
    if num == 0:
        return BASE62[0]
    result = []
    while num > 0:
        num, rem = divmod(num, 62)
        result.append(BASE62[rem])
    return "".join(reversed(result))


@app.route("/shorten", methods=["POST"])
def shorten():
    global counter
    data = request.get_json()
    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' field"}), 400

    long_url = data["url"]
    counter += 1
    short_id = encode_base62(counter)
    url_store[short_id] = long_url

    return jsonify({
        "short_id": short_id,
        "short_url": f"http://localhost:5000/{short_id}",
        "original_url": long_url
    }), 201


@app.route("/<short_id>")
def redirect_to_url(short_id):
    long_url = url_store.get(short_id)
    if long_url:
        return redirect(long_url, code=302)
    return jsonify({"error": "Short ID not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
