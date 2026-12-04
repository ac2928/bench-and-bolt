"""Saving and loading repair requests in SQLite (Member B part, built by Aarav)."""

import os
import sqlite3

from flask import current_app, g

from .status import PENDING, STATUSES, can_change, can_flag

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rider_label TEXT NOT NULL,
    bike_type TEXT NOT NULL CHECK (bike_type IN ('city', 'road', 'other')),
    problem TEXT NOT NULL,
    preferred_day TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    needs_follow_up INTEGER NOT NULL DEFAULT 0 CHECK (needs_follow_up IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db(app):
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        add_follow_up_column(db)
    app.teardown_appcontext(close_db)


def add_follow_up_column(db):
    """Older databases were made before the flag existed: add it, default No."""
    columns = [row["name"] for row in db.execute("PRAGMA table_info(requests)")]
    if "needs_follow_up" not in columns:
        db.execute(
            "ALTER TABLE requests ADD COLUMN needs_follow_up"
            " INTEGER NOT NULL DEFAULT 0 CHECK (needs_follow_up IN (0, 1))"
        )
        db.commit()


def add_request(values):
    """Save one valid request as Pending review. Returns its new id."""
    db = get_db()
    cursor = db.execute(
        "INSERT INTO requests (rider_label, bike_type, problem, preferred_day, status)"
        " VALUES (?, ?, ?, ?, ?)",
        (
            values["rider_label"],
            values["bike_type"],
            values["problem"],
            values["preferred_day"],
            PENDING,
        ),
    )
    db.commit()
    return cursor.lastrowid


def list_requests():
    """All requests, oldest first."""
    return get_db().execute("SELECT * FROM requests ORDER BY id").fetchall()


def get_request(request_id):
    return (
        get_db()
        .execute("SELECT * FROM requests WHERE id = ?", (request_id,))
        .fetchone()
    )


def change_status(request_id, new_status):
    """Apply a status change only if the rules allow it. Returns True if saved."""
    row = get_request(request_id)
    if row is None or new_status not in STATUSES:
        return False
    if not can_change(row["status"], new_status):
        return False
    db = get_db()
    db.execute(
        "UPDATE requests SET status = ? WHERE id = ? AND status = ?",
        (new_status, request_id, row["status"]),
    )
    db.commit()
    return True


def set_follow_up(request_id, needed):
    """Set or clear the flag only while Pending review. Returns True if saved."""
    row = get_request(request_id)
    if row is None or not can_flag(row["status"]):
        return False
    db = get_db()
    db.execute(
        "UPDATE requests SET needs_follow_up = ? WHERE id = ? AND status = ?",
        (1 if needed else 0, request_id, PENDING),
    )
    db.commit()
    return True
