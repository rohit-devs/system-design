"""
Task 3: Simple Round-Robin Load Balancer Simulation

Forwards incoming requests to three backend servers in round-robin fashion.
Uses the requests library to forward traffic.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
import itertools
import threading

# Backend servers
BACKENDS = [
    "http://localhost:8001",
    "http://localhost:8002",
    "http://localhost:8003",
]

# Round-robin cycle
backend_cycle = itertools.cycle(BACKENDS)
lock = threading.Lock()


class LoadBalancerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[LB] {args[0]}")

    def do_GET(self):
        with lock:
            backend = next(backend_cycle)

        try:
            # Forward the request to the chosen backend
            response = requests.get(backend, timeout=2)
            body = response.content

            self.send_response(response.status_code)
            self.send_header("Content-Type", response.headers.get("Content-Type", "text/plain"))
            self.send_header("X-Backend-Server", backend)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

            print(f"  → Forwarded to {backend} | Response: {body.decode()}")
        except requests.RequestException as e:
            msg = f"Backend {backend} unavailable: {e}".encode()
            self.send_response(502)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)


def run_load_balancer(port=9000):
    server = HTTPServer(("0.0.0.0", port), LoadBalancerHandler)
    print(f"Load Balancer running on http://localhost:{port}")
    print("Round-robin across:", BACKENDS)
    print("Send requests to http://localhost:9000/")
    server.serve_forever()


if __name__ == "__main__":
    run_load_balancer()
