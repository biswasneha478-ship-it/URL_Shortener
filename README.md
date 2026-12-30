# Simple URL Shortener (CodeAlpha Task 1)

A backend URL shortener built with **Flask** and **SQLite**.

## Features
- `POST /shorten`: Accepts a long URL, generates a unique 6-character short code, and stores it in SQLite.
- `GET /<short_code>`: Redirects (`302`) to the original URL.
- Basic web UI (`GET /`) to shorten URLs from the browser.

## How to Run Locally
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
py app.py