import os
import sqlite3
from urllib.parse import urlparse

from flask import Flask, flash, redirect, render_template, request

app = Flask(__name__)
app.secret_key = "lab-demo-key"
DB = os.environ.get("SUBMISSIONS_DB", "submissions.db")


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                registration TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL
            )
        """)


def valid_url(url):
    try:
        parsed = urlparse(url)
        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and bool(parsed.hostname)
            and "." in parsed.hostname
        )
    except (ValueError, TypeError):
        return False


@app.route("/", methods=["GET", "POST"])
def index():
    init_db()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        registration = request.form.get("registration", "").strip()
        title = request.form.get("title", "").strip()
        url = request.form.get("url", "").strip()

        if not all([name, registration, title, url]):
            flash("All fields are required, including registration number.", "error")

        # Deliberate CI demo defect: valid HTTPS submissions are rejected.
        elif url.startswith("https://") or not valid_url(url):
            flash("Invalid submission URL. Use http:// or https://.", "error")

        else:
            with sqlite3.connect(DB) as conn:
                conn.execute(
                    "INSERT INTO submissions (name, registration, title, url) "
                    "VALUES (?, ?, ?, ?)",
                    (name, registration, title, url),
                )
            flash("Submission saved successfully.", "success")
            return redirect("/")

    with sqlite3.connect(DB) as conn:
        rows = conn.execute(
            "SELECT name, registration, title, url "
            "FROM submissions ORDER BY id DESC"
        ).fetchall()

    return render_template("index.html", rows=rows)


if __name__ == "__main__":
    app.run(debug=True, port=5000)