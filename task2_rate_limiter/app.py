"""
Task 2: Rate Limiter Mini
Protects an API endpoint by limiting each user to 5 requests per minute.

Endpoint:
  GET /data  - Returns data if under limit, otherwise "Too Many Requests..."

User identification: via X-User-ID header (or query param ?user_id=)
Uses in-memory dictionary of timestamps.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import time
import threading
from collections import defaultdict

# Rate limit configuration
MAX_REQUESTS = 5
WINDOW_SECONDS = 60

# In-memory store: user_id -> list of timestamps
request_log = defaultdict(list)
lock = threading.Lock()


class RateLimiterHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")

    def do_GET(self):
        if self.path.startswith("/data"):
            # Identify user
            user_id = self.headers.get("X-User-ID")
            if not user_id:
                # Fallback to query param
                query = parse_qs(urlparse(self.path).query)
                user_id = query.get("user_id", [None])[0]

            if not user_id:
                self._send_json(400, {
                    "error": "Missing user identifier. Provide X-User-ID header or ?user_id= query param"
                })
                return

            now = time.time()

            with lock:
                # Clean old timestamps outside the window
                timestamps = request_log[user_id]
                request_log[user_id] = [ts for ts in timestamps if now - ts < WINDOW_SECONDS]

                current_count = len(request_log[user_id])

                if current_count >= MAX_REQUESTS:
                    self._send_response(429, "Too Many Requests: Try again later.")
                    return

                # Allow the request and record it
                request_log[user_id].append(now)

            remaining = MAX_REQUESTS - (current_count + 1)
            self._send_json(200, {
                "message": "Here is your data!",
                "user_id": user_id,
                "requests_remaining": remaining,
                "window_seconds": WINDOW_SECONDS
            })
        else:
            self._send_json(200, {
                "message": "Rate Limiter Mini",
                "endpoint": "GET /data",
                "limit": f"{MAX_REQUESTS} requests per {WINDOW_SECONDS} seconds",
                "usage": "Pass X-User-ID header or ?user_id= query parameter"
            })

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_response(self, status: int, message: str):
        body = message.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server(port=5001):
    server = HTTPServer(("0.0.0.0", port), RateLimiterHandler)
    print(f"Rate Limiter running on http://localhost:{port}")
    print(f"Limit: {MAX_REQUESTS} requests per {WINDOW_SECONDS} seconds per user")
    print("Test with: curl -H 'X-User-ID: alice' http://localhost:5001/data")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
