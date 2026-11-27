import os
import re
import sqlite3
from datetime import datetime, date
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "bolhisaab.sqlite3"
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", BASE_DIR.parent / "frontend" / "dist"))

app = Flask(__name__, static_folder=str(FRONTEND_DIST), static_url_path="")
CORS(app)


def connect():
    """Open a short-lived SQLite connection with row dictionaries."""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                kind TEXT NOT NULL CHECK(kind IN ('credit', 'payment', 'sale')),
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_customer ON transactions(customer)")
        count = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        if count == 0:
            # Friendly sample entries help judges explore the prototype immediately.
            now = datetime.now().isoformat(timespec="seconds")
            db.executemany(
                "INSERT INTO transactions(customer, amount, kind, note, created_at) VALUES (?, ?, ?, ?, ?)",
                [
                    ("Ramesh", 500, "credit", "Udhaar diya", now),
                    ("Suresh", 300, "payment", "Payment received", now),
                    ("Walk-in", 2000, "sale", "Daily sale sample", now),
                ],
            )


def clean_customer(name):
    name = re.sub(r"\s+", " ", (name or "").strip())
    return name[:60].title()


def parse_command(raw):
    """Convert a small, transparent Hindi/Hinglish command set into an action."""
    text = (raw or "").lower().strip()
    text = text.replace(",", "").replace("₹", " rupees ")
    amount_match = re.search(r"(\d+(?:\.\d+)?)", text)
    amount = float(amount_match.group(1)) if amount_match else None

    # Queries are checked before writes so "balance batao" is never misread.
    if any(word in text for word in ["total sale", "aaj ki sale", "आज की बिक्री", "sale batao"]):
        return {"action": "today_sales"}
    if any(word in text for word in ["total udhaar", "kul udhaar", "कुल उधार"]):
        return {"action": "total_credit"}
    if any(word in text for word in ["balance", "kitna", "कितना", "hisab", "हिसाब"]):
        name = extract_customer(text, amount_match)
        if name:
            return {"action": "customer_balance", "customer": name}
        return {"action": "help"}

    # Payment received: "Suresh ne 300 rupaye wapas kiye"
    if any(word in text for word in ["wapas", "jama", "received", "payment", "de diye", "वापस", "जमा"]):
        name = extract_customer(text, amount_match)
        if name and amount:
            return {"action": "add", "customer": name, "amount": amount, "kind": "payment"}
    # Credit given: "Ramesh ko 500 rupaye udhaar diye"
    if any(word in text for word in ["udhaar", "उधार", "liye", "liya", "diye", "diya"]):
        name = extract_customer(text, amount_match)
        if name and amount:
            return {"action": "add", "customer": name, "amount": amount, "kind": "credit"}
    # Sale: "aaj 2000 rupaye ki sale hui"
    if amount and any(word in text for word in ["sale", "bikri", "बिक्री"]):
        return {"action": "add", "customer": "Walk-in", "amount": amount, "kind": "sale"}
    return {"action": "help"}


def extract_customer(text, amount_match):
    without_amount = re.sub(r"\d+(?:\.\d+)?", " ", text)
    fillers = [
        "rupaye", "rupee", "rs", "ka", "ki", "ko", "ne", "se", "par",
        "udhaar", "wapas", "jama", "liye", "liya", "diye", "diya",
        "batao", "kitna", "hai", "hisaab", "balance", "payment", "received",
        "कर", "रुपये", "उधार", "वापस", "जमा", "कितना", "बताओ"
    ]
    tokens = [t for t in re.findall(r"[a-zA-Z]+", without_amount) if t not in fillers]
    # Ignore command words; the first remaining token is the customer name.
    ignored = {"aaj", "ki", "total", "sale", "hui", "bikri", "customer"}
    tokens = [t for t in tokens if t not in ignored]
    return clean_customer(tokens[0]) if tokens else None


def customer_balance(db, customer):
    rows = db.execute(
        "SELECT kind, COALESCE(SUM(amount), 0) AS total FROM transactions WHERE lower(customer)=lower(?) GROUP BY kind",
        (customer,),
    ).fetchall()
    totals = {row["kind"]: row["total"] for row in rows}
    return round(totals.get("credit", 0) - totals.get("payment", 0), 2)


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "app": "BolHisaab"})


@app.get("/api/summary")
def summary():
    today = date.today().isoformat()
    with connect() as db:
        sales = db.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='sale' AND date(created_at)=?",
            (today,),
        ).fetchone()[0]
        credit = db.execute(
            "SELECT COALESCE(SUM(CASE WHEN kind='credit' THEN amount ELSE -amount END),0) FROM transactions"
        ).fetchone()[0]
        customers = db.execute(
            "SELECT COUNT(DISTINCT customer) FROM transactions WHERE customer != 'Walk-in'"
        ).fetchone()[0]
    return jsonify({"today_sales": round(sales, 2), "outstanding": round(credit, 2), "customers": customers})


@app.get("/api/transactions")
def transactions():
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM transactions ORDER BY id DESC LIMIT 50"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/command")
def command():
    payload = request.get_json(silent=True) or {}
    raw = payload.get("text", "")
    parsed = parse_command(raw)
    with connect() as db:
        action = parsed["action"]
        if action == "add":
            db.execute(
                "INSERT INTO transactions(customer, amount, kind, note, created_at) VALUES (?, ?, ?, ?, ?)",
                (parsed["customer"], parsed["amount"], parsed["kind"], raw, datetime.now().isoformat(timespec="seconds")),
            )
            balance = customer_balance(db, parsed["customer"])
            label = "udhaar add hua" if parsed["kind"] == "credit" else (
                "payment record hua" if parsed["kind"] == "payment" else "sale record hui"
            )
            message = f"{parsed['customer']} ka {label}. Naya balance {balance:.0f} rupaye."
            result = {"ok": True, "type": "added", "message": message, "balance": balance, "parsed": parsed}
        elif action == "customer_balance":
            balance = customer_balance(db, parsed["customer"])
            result = {"ok": True, "type": "balance", "message": f"{parsed['customer']} ka baaki udhaar {balance:.0f} rupaye hai.", "balance": balance}
        elif action == "today_sales":
            total = db.execute(
                "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='sale' AND date(created_at)=?",
                (date.today().isoformat(),),
            ).fetchone()[0]
            result = {"ok": True, "type": "sales", "message": f"Aaj ki total sale {total:.0f} rupaye hai.", "amount": total}
        elif action == "total_credit":
            total = db.execute(
                "SELECT COALESCE(SUM(CASE WHEN kind='credit' THEN amount ELSE -amount END),0) FROM transactions"
            ).fetchone()[0]
            result = {"ok": True, "type": "credit", "message": f"Sabhi customers ka total baaki udhaar {total:.0f} rupaye hai.", "amount": total}
        else:
            result = {
                "ok": False, "type": "help",
                "message": "Main samajh nahi paaya. Aise boliye: Ramesh ko 500 rupaye udhaar diye, ya Ramesh ka balance batao."
            }
    return jsonify(result)


@app.delete("/api/transactions/<int:transaction_id>")
def delete_transaction(transaction_id):
    with connect() as db:
        cursor = db.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
        if cursor.rowcount == 0:
            return jsonify({"ok": False, "error": "Transaction not found"}), 404
    return jsonify({"ok": True})


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path.startswith("api/"):
        return jsonify({"error": "Not found"}), 404
    candidate = FRONTEND_DIST / path
    if path and candidate.is_file():
        return send_from_directory(FRONTEND_DIST, path)
    index = FRONTEND_DIST / "index.html"
    if index.exists():
        return send_from_directory(FRONTEND_DIST, "index.html")
    return "Frontend build missing. Run the app with Docker Compose or start Vite separately.", 503


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=3000)
