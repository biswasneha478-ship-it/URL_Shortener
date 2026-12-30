import random
import sqlite3
import string
from datetime import datetime
from flask import Flask, jsonify, redirect, render_template, request

app = Flask(__name__)
DB_PATH = "urls.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json(silent=True) or {}
    original_url = (data.get("url") or request.form.get("url") or "").strip()

    if not (original_url.startswith("http://") or original_url.startswith("https://")):
        return jsonify({"error": "URL must start with http:// or https://"}), 400

    with get_db() as conn:
        while True:
            code = generate_code()
            existing = conn.execute(
                "SELECT 1 FROM urls WHERE short_code = ?", (code,)
            ).fetchone()
            if not existing:
                break

        created_at = datetime.utcnow().isoformat()
        conn.execute(
            "INSERT INTO urls (short_code, original_url, created_at) VALUES (?, ?, ?)",
            (code, original_url, created_at),
        )
        conn.commit()

    short_url = request.host_url + code
    return jsonify({"short_code": code, "short_url": short_url, "original_url": original_url}), 201


@app.route("/<short_code>", methods=["GET"])
def redirect_to_url(short_code):
    with get_db() as conn:
        row = conn.execute(
            "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
        ).fetchone()

    if row is None:
        return "Short URL not found", 404

    return redirect(row["original_url"], code=302)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)