# Assignment: System Design

**Student Name:** [Your Name]  
**Date:** December 10, 2026  
**Assignment Title:** System Design – URL Shortener, Rate Limiter & Load Balancer  

---

## 1. Project Documentation – Overview

This assignment implements three interconnected mini-projects that demonstrate core system design concepts:

1. **Task 1 – URL Shortener Lite**: A simple service that shortens long URLs using Base62 encoding and stores mappings in an in-memory dictionary.
2. **Task 2 – Rate Limiter Mini**: Protects an API endpoint by limiting each user to 5 requests per minute using timestamp tracking.
3. **Task 3 – Load Balancer Simulation**: A round-robin load balancer that distributes traffic across three mock backend servers.

**Technology choices:**
- Primary implementation uses Python’s built-in `http.server` module (no external web framework required) so the code runs anywhere with only the standard library + `requests`.
- Equivalent Flask implementations are also provided (`flask_app.py`) for environments where Flask is installed, matching the assignment hints.

All code is located under the `system_design/` folder with one subdirectory per task.

---

## 2. Step-by-Step Implementation

### Task 1: URL Shortener Lite

#### Approach
- Two endpoints: `POST /shorten` and `GET /{shortId}`.
- Short IDs are generated with a simple Base62 encoder from an auto-incrementing counter.
- Mappings are kept in an in-memory Python dictionary (thread-safe with a lock).
- On `GET /{shortId}` a 302 redirect is returned to the original URL.

#### Key Code – Base62 Encoding & Storage

```python
BASE62 = string.digits + string.ascii_letters  # 0-9a-zA-Z

def encode_base62(num: int) -> str:
    if num == 0:
        return BASE62[0]
    result = []
    while num > 0:
        num, rem = divmod(num, 62)
        result.append(BASE62[rem])
    return "".join(reversed(result))

# In-memory store
url_store = {}          # short_id -> long_url
counter = 0
```

#### Key Code – POST /shorten

```python
# Accept JSON body: {"url": "https://example.com/..."}
long_url = data.get("url")
# Validate scheme & netloc
counter += 1
short_id = encode_base62(counter)
url_store[short_id] = long_url
return {"short_id": short_id, "short_url": f"http://localhost:5000/{short_id}", ...}
```

#### Key Code – GET /{shortId}

```python
long_url = url_store.get(path)
if long_url:
    # HTTP 302 Redirect
    self.send_response(302)
    self.send_header("Location", long_url)
    ...
```

#### Process Description
- Base62 produces short, URL-safe IDs (e.g., 1 → "1", 62 → "10", etc.).
- In-memory dictionary is sufficient for a lite prototype; for production one would use Redis or a database.
- Counter + lock guarantees uniqueness under concurrent requests.

#### How to Run & Test

```bash
cd task1_url_shortener
python3 app.py
# In another terminal:
curl -X POST http://localhost:5000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.example.com/very/long/path"}'

# Response:
# {"short_id": "1", "short_url": "http://localhost:5000/1", "original_url": "..."}

curl -v http://localhost:5000/1
# → 302 redirect to the original URL
```

**Sample Test Output:**
```
POST /shorten → {"short_id": "1", "short_url": "http://localhost:5000/1", ...}
POST /shorten → {"short_id": "2", "short_url": "http://localhost:5000/2", ...}
GET /1        → 302 Location: https://www.example.com/very/long/path
GET /2        → 302 Location: https://github.com
GET /xyz      → 404 {"error": "Short ID 'xyz' not found"}
```

---

### Task 2: Rate Limiter Mini

#### Approach
- Endpoint: `GET /data`.
- Each user is limited to **5 requests per 60-second window**.
- User identity is taken from the `X-User-ID` header (or `?user_id=` query parameter).
- An in-memory dictionary stores a list of timestamps per user.
- On every request we prune timestamps older than 60 seconds, then check the remaining count.

#### Key Code – Rate Limiting Logic

```python
MAX_REQUESTS = 5
WINDOW_SECONDS = 60
request_log = defaultdict(list)   # user_id -> [timestamp, ...]

now = time.time()
# Remove expired entries
request_log[user_id] = [ts for ts in request_log[user_id] if now - ts < WINDOW_SECONDS]

if len(request_log[user_id]) >= MAX_REQUESTS:
    return "Too Many Requests: Try again later.", 429

request_log[user_id].append(now)
```

#### Process Description
- Sliding-window style using timestamps is simple and accurate for a mini implementation.
- Different users have independent counters (verified by testing user “alice” vs “bob”).
- After the 5th successful request the 6th and subsequent requests within the window receive HTTP 429 with the exact message required by the assignment.

#### How to Run & Test

```bash
cd task2_rate_limiter
python3 app.py

# Test (repeat rapidly)
for i in {1..7}; do
  curl -H "X-User-ID: alice" http://localhost:5001/data
done
```

**Sample Test Output:**
```
Request 1: {"message": "Here is your data!", "user_id": "alice", "requests_remaining": 4, ...}
Request 2: ... remaining: 3
Request 3: ... remaining: 2
Request 4: ... remaining: 1
Request 5: ... remaining: 0
Request 6: Too Many Requests: Try again later.
Request 7: Too Many Requests: Try again later.

# Different user still succeeds:
curl -H "X-User-ID: bob" http://localhost:5001/data
→ {"message": "Here is your data!", "user_id": "bob", "requests_remaining": 4, ...}
```

---

### Task 3: Simple Load Balancer Simulation

#### Approach
- Three independent mock backend servers (ports 8001, 8002, 8003).
  - Server 1 → “Hello from Server 1!”
  - Server 2 → “Hello from Server 2!”
  - Server 3 → “Hello from Server 3!”
- A load-balancer script listens on port 9000.
- Uses `itertools.cycle` to implement classic round-robin.
- Forwards each incoming GET request to the next backend using the `requests` library and returns the backend’s response.

#### Key Code – Round-Robin Selection

```python
BACKENDS = [
    "http://localhost:8001",
    "http://localhost:8002",
    "http://localhost:8003",
]
backend_cycle = itertools.cycle(BACKENDS)

# On each request:
with lock:
    backend = next(backend_cycle)
response = requests.get(backend, timeout=2)
# Return response body + X-Backend-Server header
```

#### Process Description
- Round-robin is the simplest load-balancing algorithm and guarantees even distribution when all servers are healthy.
- The load balancer is itself a small HTTP server so clients talk only to one address.
- A shell script `run_all.sh` starts all four processes for convenient testing.

#### How to Run & Test

```bash
cd task3_load_balancer
# Option 1 – use the helper script
./run_all.sh

# Option 2 – start manually in separate terminals
python3 server1.py &
python3 server2.py &
python3 server3.py &
python3 load_balancer.py

# Then test
for i in {1..6}; do curl http://localhost:9000/; done
```

**Sample Test Output (perfect round-robin):**
```
Request 1: Hello from Server 1!
Request 2: Hello from Server 2!
Request 3: Hello from Server 3!
Request 4: Hello from Server 1!
Request 5: Hello from Server 2!
Request 6: Hello from Server 3!
```

---

## 3. Final Notes

### Challenges Faced & Solutions

| Challenge | Solution |
|-----------|----------|
| No Flask/FastAPI available in the sandbox environment | Implemented pure-Python versions with `http.server` that are fully functional. Also provided Flask-compatible source files for students who have Flask installed. |
| Concurrent access to shared dictionaries | Protected shared state (`url_store`, `request_log`, backend cycle) with `threading.Lock`. |
| Testing redirects | Used `curl -v` / `-w "%{http_code} %{redirect_url}"` to observe 302 Location headers without following them. |
| Starting multiple servers cleanly | Created `run_all.sh` that launches all processes and handles Ctrl-C cleanup. |

### Key Learnings

1. **API Design** – Clear, minimal endpoints with proper HTTP status codes (201, 302, 404, 429) make services easy to consume and debug.
2. **Rate Limiting** – Even a simple sliding-window counter using timestamps is effective at protecting APIs from abuse. Real systems often use Redis + token-bucket or leaky-bucket algorithms for distributed rate limiting.
3. **Load Balancing** – Round-robin is straightforward and fair when backends are homogeneous. In production one would add health checks, weighted algorithms, sticky sessions, and circuit breakers.
4. **In-memory vs Persistent Storage** – Dictionaries are perfect for prototypes and demos; production services need durable stores (Redis, PostgreSQL, etc.) and careful consideration of consistency and scaling.
5. **Separation of Concerns** – Keeping the load balancer, rate limiter, and business logic (URL shortener) as independent components mirrors real microservice architectures.

### Project Structure

```
system_design/
├── task1_url_shortener/
│   ├── app.py              # Runnable pure-Python version
│   └── flask_app.py        # Flask equivalent
├── task2_rate_limiter/
│   ├── app.py
│   └── flask_app.py
├── task3_load_balancer/
│   ├── server1.py
│   ├── server2.py
│   ├── server3.py
│   ├── load_balancer.py
│   └── run_all.sh
└── System_Design_Assignment_Report.md   (this document)
```

---

*End of Report*
