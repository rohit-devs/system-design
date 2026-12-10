"""Mock Backend Server 2"""
from http.server import HTTPServer, BaseHTTPRequestHandler

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Hello from Server 2!")
    def log_message(self, format, *args):
        print(f"[Server 2] {args[0]}")

if __name__ == "__main__":
    print("Server 2 starting on port 8002...")
    HTTPServer(("0.0.0.0", 8002), Handler).serve_forever()
