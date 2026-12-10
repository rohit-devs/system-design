 # Task 1: URL Shortener

A system design implementation of a URL shortening service as part of the [`system-design`](https://github.com/rohit-devs/system-design) repository.

## Overview

This module demonstrates how long URLs are mapped to compact identifiers and resolved back to their original destinations.

- **Entry points:** `app.py` and `flask_app.py` (`[describe the difference, e.g., standalone script vs. Flask web server]`)
- **Storage / State:** `[in-memory dictionary / SQLite / file / database — confirm in code]`
- **Short code generation:** `[Base62 / hash / counter / UUID — confirm in code]`

## Project Structure

```text
task1_url_shortener/
├── app.py          # [Primary script / CLI / service entry point]
├── flask_app.py    # [Flask HTTP routes and request handlers]
└── README.md