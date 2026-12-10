"""
Task 1: URL Shortener Lite
A lightweight URL shortener service using Python's built-in http.server.
(Equivalent to Flask implementation - can be easily ported to Flask/FastAPI)

Endpoints:
  POST /shorten  - Accepts JSON {"url": "https://example.com"} and returns short ID
  GET /{shortId} - Redirects to the original URL
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import threading
import string

# In-memory storage for URL mappings: short_id -> long_url
url_store = {}
counter = 0  # Auto-incrementing counter for unique IDs
lock = threading.Lock()

# Base62 alphabet for short ID generation
BASE62 = string.digits + string.ascii_letters  # 0-9a-zA-Z


def encode_base62(num: int) -> str:
    """Convert an integer to a Base62 string (short ID)."""
    if num == 0:
        return BASE62[0]
    result = []
    while num > 0:
        num, rem = divmod(num, 62)
        result.append(BASE62[rem])
    return "".join(reversed(result))


class URLShortenerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Cleaner logging
        print(f"[{self.log_date_time_string()}] {args[0]}")

    def do_POST(self):
        if self.path == "/shorten":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")

            try:
                data = json.loads(body)
                long_url = data.get("url")
                if not long_url:
                    self._send_json(400, {"error": "Missing 'url' field"})
                    return

                # Basic URL validation
                parsed = urlparse(long_url)
                if not parsed.scheme or not parsed.netloc:
                    self._send_json(400, {"error": "Invalid URL. Must include scheme (http/https)"})
                    return

                global counter
                with lock:
                    counter += 1
                    short_id = encode_base62(counter)
                    url_store[short_id] = long_url

                self._send_json(201, {
                    "short_id": short_id,
                    "short_url": f"http://localhost:5000/{short_id}",
                    "original_url": long_url
                })
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Invalid JSON body"})
        else:
            self._send_json(404, {"error": "Not Found"})

    def do_GET(self):
        # Extract short_id from path (e.g., /abc123)
        path = self.path.lstrip("/")
        if not path or path == "favicon.ico":
            self._send_json(200, {
                "message": "URL Shortener Lite",
                "endpoints": {
                    "POST /shorten": "Create short URL. Body: {\"url\": \"https://...\"}",
                    "GET /{shortId}": "Redirect to original URL"
                }
            })
            return

        long_url = url_store.get(path)
        if long_url:
            # 302 Redirect
            self.send_response(302)
            self.send_header("Location", long_url)
            self.end_headers()
        else:
            self._send_json(404, {"error": f"Short ID '{path}' not found"})

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server(port=5000):
    server = HTTPServer(("0.0.0.0", port), URLShortenerHandler)
    print(f"URL Shortener running on http://localhost:{port}")
    print("Endpoints:")
    print("  POST /shorten  - Create short URL")
    print("  GET  /{id}     - Redirect to original")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
