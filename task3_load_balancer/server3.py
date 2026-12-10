"""Mock Backend Server 3"""
from http.server import HTTPServer, BaseHTTPRequestHandler

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Hello from Server 3!")
    def log_message(self, format, *args):
        print(f"[Server 3] {args[0]}")

if __name__ == "__main__":
    print("Server 3 starting on port 8003...")
    HTTPServer(("0.0.0.0", 8003), Handler).serve_forever()
