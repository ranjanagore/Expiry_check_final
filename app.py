from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import date, datetime
from pathlib import Path
import os
import requests

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "medicheck.db"
app = Flask(__name__)

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS medicine_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_name TEXT NOT NULL,
                batch_number TEXT,
                expiry_date TEXT NOT NULL,
                status TEXT NOT NULL,
                days_remaining INTEGER,
                checked_at TEXT NOT NULL
            )
        """)

def expiry_analysis(name, expiry_text):
    expiry = date.fromisoformat(expiry_text)
    days = (expiry - date.today()).days
    if days < 0:
        status = "EXPIRED"
        explanation = f"{name} passed its entered expiry date {abs(days)} day(s) ago. It should not be used."
        advice = "Do not take it. Keep it separate from usable medicines and ask a pharmacist about safe disposal."
    elif days <= 30:
        status = "EXPIRES TODAY" if days == 0 else "NEARING EXPIRY"
        explanation = (f"{name} reaches its entered expiry date today." if days == 0
                       else f"{name} is within {days} day(s) of its entered expiry date.")
        advice = "Check the packaging and consult a pharmacist before use. Do not use it after the labelled expiry date."
    else:
        status = "DATE NOT YET REACHED"
        explanation = f"{name} has {days} day(s) remaining until the entered expiry date."
        advice = "The date has not yet passed. This does not guarantee the medicine is suitable: follow storage instructions and check the packaging."
    return {"status": status, "days_remaining": days,
            "explanation": explanation, "advice": advice}

def ai_explanation(name, result):
    """Optional local AI explanation via Ollama. Falls back safely if unavailable."""
    model = os.getenv("OLLAMA_MODEL", "llama3.2")
    prompt = (
        "Explain this medicine expiry check in plain, simple English in 2-3 sentences. "
        "Do not diagnose, recommend taking a medicine, or override the expiry result. "
        "Tell the user to ask a pharmacist if uncertain. "
        f"Medicine: {name}. Result: {result['status']}. "
        f"Days remaining: {result['days_remaining']}."
    )
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=20
        )
        response.raise_for_status()
        text = response.json().get("response", "").strip()
        return text or result["explanation"]
    except (requests.RequestException, ValueError, KeyError):
        return result["explanation"] + " (Local AI service is not running; standard explanation shown.)"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/check", methods=["POST"])
def check():
    data = request.get_json(force=True)
    name = str(data.get("name", "")).strip()
    expiry = str(data.get("expiry", "")).strip()
    if not name or not expiry:
        return jsonify({"error": "Medicine name and expiry date are required."}), 400
    try:
        result = expiry_analysis(name, expiry)
    except ValueError:
        return jsonify({"error": "Please enter a valid expiry date in YYYY-MM-DD format."}), 400
    result["ai_explanation"] = ai_explanation(name, result)
    return jsonify(result)

@app.route("/api/records", methods=["POST"])
def save_record():
    data = request.get_json(force=True)
    name = str(data.get("name", "")).strip()
    expiry = str(data.get("expiry", "")).strip()
    if not name or not expiry:
        return jsonify({"error": "Medicine name and expiry date are required."}), 400
    try:
        date.fromisoformat(expiry)
    except ValueError:
        return jsonify({"error": "Invalid date."}), 400
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            """INSERT INTO medicine_checks
            (medicine_name,batch_number,expiry_date,status,days_remaining,checked_at)
            VALUES (?,?,?,?,?,?)""",
            (name, data.get("batch", ""), expiry, data.get("status", ""),
             data.get("days_remaining"), datetime.now().isoformat(timespec="seconds"))
        )
    return jsonify({"saved": True})

@app.route("/api/records", methods=["GET"])
def records():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM medicine_checks ORDER BY id DESC").fetchall()
    return jsonify([dict(row) for row in rows])

if __name__ == "__main__":
    init_db()
    print("MediCheck running at http://127.0.0.1:5000")
    app.run(debug=True)
