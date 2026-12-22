"""SQLite connection helper and query functions for the Incident Command Board."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "incidents.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

SEVERITIES = ("SEV1", "SEV2", "SEV3")
STATUSES = ("Investigating", "Identified", "Monitoring", "Resolved")
ACTION_STATUSES = ("Open", "Done")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text())


# -- Incidents ---------------------------------------------------------

def create_incident(title: str, severity: str, description: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO incidents (title, severity, description, status, started_at) "
            "VALUES (?, ?, ?, 'Investigating', ?)",
            (title, severity, description, now_iso()),
        )
        return cur.lastrowid


def list_incidents():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY "
            "(status = 'Resolved'), started_at DESC"
        ).fetchall()
        return rows


def get_incident(incident_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()


def update_incident_status(incident_id: int, new_status: str) -> None:
    with get_connection() as conn:
        resolved_at = now_iso() if new_status == "Resolved" else None
        conn.execute(
            "UPDATE incidents SET status = ?, resolved_at = ? WHERE id = ?",
            (new_status, resolved_at, incident_id),
        )
        conn.execute(
            "INSERT INTO timeline_entries (incident_id, created_at, kind, content) "
            "VALUES (?, ?, 'status_change', ?)",
            (incident_id, now_iso(), f"Status changed to {new_status}"),
        )


# -- Timeline entries ----------------------------------------------------

def add_timeline_entry(incident_id: int, content: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO timeline_entries (incident_id, created_at, kind, content) "
            "VALUES (?, ?, 'update', ?)",
            (incident_id, now_iso(), content),
        )


def list_timeline_entries(incident_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM timeline_entries WHERE incident_id = ? "
            "ORDER BY created_at DESC, id DESC",
            (incident_id,),
        ).fetchall()


# -- Action items ----------------------------------------------------

def add_action_item(incident_id: int, description: str, owner: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO action_items (incident_id, description, owner, status, created_at) "
            "VALUES (?, ?, ?, 'Open', ?)",
            (incident_id, description, owner, now_iso()),
        )


def complete_action_item(incident_id: int, item_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE action_items SET status = 'Done', done_at = ? "
            "WHERE id = ? AND incident_id = ?",
            (now_iso(), item_id, incident_id),
        )


def list_action_items(incident_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM action_items WHERE incident_id = ? "
            "ORDER BY (status = 'Done'), created_at ASC",
            (incident_id,),
        ).fetchall()


# -- Responders ----------------------------------------------------

def add_responder(incident_id: int, name: str, role: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO responders (incident_id, name, role) VALUES (?, ?, ?)",
            (incident_id, name, role),
        )


def list_responders(incident_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM responders WHERE incident_id = ? ORDER BY id ASC",
            (incident_id,),
        ).fetchall()
