
---

### 3. `task3_load_balancer/README.md`

```markdown
# Task 3: Load Balancer

A system design implementation of request distribution across multiple backend server instances as part of the [`system-design`](https://github.com/rohit-devs/system-design) repository.

## Overview

This module simulates a reverse-proxy or traffic-routing layer that distributes incoming client requests across multiple backend worker servers.

- **Load-balancing strategy:** `[Round Robin / Weighted / Least Connections / Random — confirm in load_balancer.py]`
- **Backend nodes:** `server1.py`, `server2.py`, `server3.py` (`[list their listening hosts/ports]`)
- **Proxy / Balancer:** `load_balancer.py` (`[list its listening host/port]`)
- **Helper script:** `run_all.sh` (Bash startup script for Linux/macOS/Git Bash; on Windows PowerShell, start each script in its own process)

## Project Structure

```text
task3_load_balancer/
├── load_balancer.py  # [Routes incoming requests to backend servers]
├── server1.py        # [Backend server instance 1]
├── server2.py        # [Backend server instance 2]
├── server3.py        # [Backend server instance 3]
├── run_all.sh        # [Shell script to launch backends and load balancer]
└── README.md
