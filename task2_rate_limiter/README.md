
---

### 2. `task2_rate_limiter/README.md`

```markdown
# Task 2: Rate Limiter

A system design implementation of API/request rate limiting as part of the [`system-design`](https://github.com/rohit-devs/system-design) repository.

## Overview

This module controls request throughput per client or key to protect backend services from bursts, abuse, or noisy neighbors.

- **Entry points:** `app.py` and `flask_app.py` (`[describe how each file is used]`)
- **Algorithm:** `[Token Bucket / Leaky Bucket / Fixed Window / Sliding Window — confirm in code]`
- **Limit & Window:** `[e.g., X requests per Y seconds — confirm in code]`
- **Client Identification:** `[Client IP / header / user ID / default key — confirm in code]`

## Project Structure

```text
task2_rate_limiter/
├── app.py          # [Core rate-limiting logic or demo runner]
├── flask_app.py    # [Flask middleware/decorator/endpoint integration]
└── README.md
