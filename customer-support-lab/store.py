"""SQLite storage: orders, conversation turns and review cases.

Every read and write takes the customer as a parameter and filters on it in SQL,
so one customer's rows never reach code that works for another customer.
"""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from llm import cosine, embed

DB_PATH = os.getenv("SUPPORT_DB", str(Path(__file__).with_name("support.db")))
CUSTOMERS = {"A": "Fatima", "B": "Ahmed"}
UNAVAILABLE = "Unavailable"

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    status   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS turns (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    customer  TEXT NOT NULL,
    event     TEXT NOT NULL,
    question  TEXT NOT NULL,
    reply     TEXT NOT NULL,
    created   TEXT NOT NULL,
    embedding TEXT NOT NULL,
    UNIQUE (customer, event)          -- a retry cannot create a second turn
);
CREATE TABLE IF NOT EXISTS cases (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer    TEXT NOT NULL,
    event       TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'waiting for staff',
    frustration TEXT NOT NULL DEFAULT 'unknown',
    summary     TEXT NOT NULL DEFAULT '',
    created     TEXT NOT NULL,
    UNIQUE (customer, event)          -- a retry returns the same case
);
"""


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    return con


def init_db() -> None:
    with closing(connect()) as con, con:
        con.executescript(SCHEMA)
        con.executemany(
            "INSERT OR IGNORE INTO orders VALUES (?, ?, ?)",
            [("A101", "A", "Shipped, ETA two days"), ("B202", "B", "Processing")],
        )


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def check_customer(customer: str) -> None:
    if customer not in CUSTOMERS:
        raise ValueError("Unknown customer")


def order_status(customer: str, order: str) -> str:
    """Status for the owner. Same answer for 'not yours' and 'does not exist'."""
    with closing(connect()) as con:
        row = con.execute(
            "SELECT status FROM orders WHERE order_id = ? AND customer = ?",
            (order.strip().upper(), customer),
        ).fetchone()
    return row["status"] if row else UNAVAILABLE


def save_turn(customer: str, event: str, question: str, reply: str) -> str:
    """Store a turn once per (customer, event). Returns 'stored' or 'duplicate'."""
    check_customer(customer)
    with closing(connect()) as con:
        seen = con.execute(
            "SELECT 1 FROM turns WHERE customer = ? AND event = ?", (customer, event)
        ).fetchone()
    if seen:
        return "duplicate"
    vector = json.dumps(embed(f"Question: {question}\nReply: {reply}"))
    with closing(connect()) as con, con:
        # OR IGNORE + UNIQUE also covers two retries arriving at the same moment.
        cur = con.execute(
            "INSERT OR IGNORE INTO turns (customer, event, question, reply, created, embedding)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (customer, event, question, reply, now(), vector),
        )
    return "stored" if cur.rowcount else "duplicate"


def all_turns(customer: str) -> list[sqlite3.Row]:
    """This customer's turns only, oldest first."""
    with closing(connect()) as con:
        return con.execute(
            "SELECT * FROM turns WHERE customer = ? ORDER BY id", (customer,)
        ).fetchall()


def recall_turns(customer: str, question: str) -> list[dict]:
    """The closest past turn plus the latest one, without duplicates.

    Returns an empty list when the customer has no history.
    """
    check_customer(customer)
    turns = all_turns(customer)  # filtered by customer BEFORE any similarity
    if not turns:
        return []
    q = embed(question)
    closest = max(turns, key=lambda t: cosine(q, json.loads(t["embedding"])))
    latest = turns[-1]
    picked = [("closest", closest)]
    if latest["id"] != closest["id"]:
        picked.append(("latest", latest))
    return [
        {"why": why, "question": t["question"], "reply": t["reply"], "time": t["created"]}
        for why, t in picked
    ]


def open_case(customer: str, event: str, frustration: str = "unknown", summary: str = "") -> str:
    """Record a review case once per (customer, event) and return its reference."""
    check_customer(customer)
    if frustration not in ("low", "medium", "high"):
        frustration = "unknown"
    find = "SELECT id FROM cases WHERE customer = ? AND event = ?"
    with closing(connect()) as con, con:
        row = con.execute(find, (customer, event)).fetchone()
        if row:
            return f"CASE-{row['id']:04d}"
        con.execute(
            "INSERT OR IGNORE INTO cases (customer, event, frustration, summary, created)"
            " VALUES (?, ?, ?, ?, ?)",
            (customer, event, frustration, summary[:200], now()),
        )
        row = con.execute(find, (customer, event)).fetchone()
    return f"CASE-{row['id']:04d}"


def count_cases(customer: str, event: str) -> int:
    with closing(connect()) as con:
        return con.execute(
            "SELECT COUNT(*) FROM cases WHERE customer = ? AND event = ?", (customer, event)
        ).fetchone()[0]


if __name__ == "__main__":
    # `python store.py` creates the database and runs the Section 7 checkpoint.
    init_db()
    with closing(connect()) as con:
        print("orders:", [tuple(r) for r in con.execute("SELECT * FROM orders")])
        print("cases :", [tuple(r) for r in con.execute("SELECT * FROM cases")])
        print("turns :", [tuple(r)[:5] for r in con.execute("SELECT * FROM turns")])
    print("A asks A101:", order_status("A", "A101"))
    print("B asks A101:", order_status("B", "A101"))
    print("B asks B202:", order_status("B", "B202"))
