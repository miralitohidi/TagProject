
import os
import sqlite3
import requests
from flask import Flask, abort, render_template_string

app = Flask(__name__)

DB_FILE = "/tmp/tags.db"
DRIVE_FILE_ID = "1j3_eMi0mnHdnk6UbYCiH26ME-JBq8QsN"

def download_database():
    if os.path.exists(DB_FILE):
        return

    url = "https://drive.google.com/uc"
    response = requests.get(
        url,
        params={"export": "download", "id": DRIVE_FILE_ID},
        timeout=30
    )
    response.raise_for_status()

    if not response.content.startswith(b"SQLite format 3"):
        raise RuntimeError("Could not download a valid SQLite database.")

    with open(DB_FILE, "wb") as file:
        file.write(response.content)

@app.route("/")
def home():
    return "Tag Information System is running."

@app.route("/Tag/<tag>")
def show_tag(tag):
    download_database()

    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row

    record = connection.execute(
        "SELECT * FROM Tags WHERE tag = ?",
        (tag,)
    ).fetchone()

    connection.close()

    if record is None:
        abort(404, "Tag not found")

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{{ record['tag'] }}</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                padding: 30px;
            }
            .card {
                background: white;
                max-width: 450px;
                margin: auto;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 2px 12px #0002;
            }
            h2 { color: #164b78; }
            .value { font-size: 28px; font-weight: bold; }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>Equipment Information</h2>
            <p>Tag Number</p>
            <h3>{{ record['tag'] }}</h3>
            <p>Value</p>
            <div class="value">{{ record['value'] }}</div>
        </div>
    </body>
    </html>
    """, record=record)
