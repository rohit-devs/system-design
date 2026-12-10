# System Design Assignment – Implementation

This repository contains complete, working solutions for the three tasks:

| Task | Folder | Port | Description |
|------|--------|------|-------------|
| 1. URL Shortener Lite | `task1_url_shortener/` | 5000 | POST /shorten, GET /{id} with Base62 + in-memory store |
| 2. Rate Limiter Mini  | `task2_rate_limiter/`  | 5001 | GET /data limited to 5 req/min per user |
| 3. Load Balancer      | `task3_load_balancer/` | 9000 (LB) + 8001-8003 | Round-robin across 3 mock servers |

## Quick Start

### Task 1
```bash
cd task1_url_shortener
python3 app.py
# curl -X POST http://localhost:5000/shorten -H "Content-Type: application/json" -d '{"url":"https://example.com"}'
```

### Task 2
```bash
cd task2_rate_limiter
python3 app.py
# curl -H "X-User-ID: alice" http://localhost:5001/data
```

### Task 3
```bash
cd task3_load_balancer
./run_all.sh
# curl http://localhost:9000/
```

## Documentation
See **System_Design_Assignment_Report.md** (or the `.docx` version) for full explanations, code snippets, test outputs, challenges, and key learnings. That document is ready to be copied into Google Docs for submission.
