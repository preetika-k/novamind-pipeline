"""SQLite database layer for NovaMind marketing pipeline."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "data" / "novamind.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            blog_title TEXT,
            blog_outline TEXT,
            blog_draft TEXT,
            status TEXT DEFAULT 'draft',
            created_at TEXT DEFAULT (datetime('now')),
            sent_at TEXT
        );

        CREATE TABLE IF NOT EXISTS newsletters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER NOT NULL,
            persona TEXT NOT NULL,
            subject TEXT,
            body TEXT,
            crm_email_id TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id)
        );

        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            first_name TEXT,
            last_name TEXT,
            persona TEXT NOT NULL,
            crm_contact_id TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS variants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER NOT NULL,
            variant_type TEXT NOT NULL,
            persona TEXT,
            title TEXT,
            content TEXT NOT NULL,
            is_selected INTEGER DEFAULT 0,
            revision_of INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
            FOREIGN KEY (revision_of) REFERENCES variants(id)
        );

        CREATE TABLE IF NOT EXISTS analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER NOT NULL,
            newsletter_id INTEGER NOT NULL,
            persona TEXT NOT NULL,
            sends INTEGER DEFAULT 0,
            opens INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            unsubscribes INTEGER DEFAULT 0,
            open_rate REAL DEFAULT 0.0,
            click_rate REAL DEFAULT 0.0,
            unsubscribe_rate REAL DEFAULT 0.0,
            ai_summary TEXT,
            recorded_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
            FOREIGN KEY (newsletter_id) REFERENCES newsletters(id)
        );
    """)
    conn.commit()
    conn.close()


# --- Campaign helpers ---

def create_campaign(topic: str, blog_title: str, blog_outline: str, blog_draft: str) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO campaigns (topic, blog_title, blog_outline, blog_draft) VALUES (?, ?, ?, ?)",
        (topic, blog_title, blog_outline, blog_draft),
    )
    campaign_id = cur.lastrowid
    conn.commit()
    conn.close()
    return campaign_id


def update_campaign_status(campaign_id: int, status: str):
    conn = get_connection()
    updates = {"status": status}
    if status == "sent":
        updates["sent_at"] = datetime.utcnow().isoformat()
    set_clause = ", ".join(f"{k} = ?" for k in updates)
    conn.execute(f"UPDATE campaigns SET {set_clause} WHERE id = ?", (*updates.values(), campaign_id))
    conn.commit()
    conn.close()


def get_campaign(campaign_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM campaigns WHERE id = ?", (campaign_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_campaigns() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM campaigns ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Newsletter helpers ---

def create_newsletter(campaign_id: int, persona: str, subject: str, body: str) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO newsletters (campaign_id, persona, subject, body) VALUES (?, ?, ?, ?)",
        (campaign_id, persona, subject, body),
    )
    nl_id = cur.lastrowid
    conn.commit()
    conn.close()
    return nl_id


def update_newsletter_crm_id(newsletter_id: int, crm_email_id: str):
    conn = get_connection()
    conn.execute("UPDATE newsletters SET crm_email_id = ? WHERE id = ?", (crm_email_id, newsletter_id))
    conn.commit()
    conn.close()


def get_newsletters_for_campaign(campaign_id: int) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM newsletters WHERE campaign_id = ? ORDER BY persona", (campaign_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Contact helpers ---

def upsert_contact(email: str, first_name: str, last_name: str, persona: str, crm_contact_id: str = None) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO contacts (email, first_name, last_name, persona, crm_contact_id)
           VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(email) DO UPDATE SET
             first_name=excluded.first_name,
             last_name=excluded.last_name,
             persona=excluded.persona,
             crm_contact_id=COALESCE(excluded.crm_contact_id, contacts.crm_contact_id)""",
        (email, first_name, last_name, persona, crm_contact_id),
    )
    contact_id = cur.lastrowid
    conn.commit()
    conn.close()
    return contact_id


def get_contacts_by_persona(persona: str) -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM contacts WHERE persona = ?", (persona,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_contacts() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM contacts ORDER BY persona, last_name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Analytics helpers ---

def save_analytics(campaign_id: int, newsletter_id: int, persona: str, metrics: dict, ai_summary: str = None) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO analytics (campaign_id, newsletter_id, persona, sends, opens, clicks,
           unsubscribes, open_rate, click_rate, unsubscribe_rate, ai_summary)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            campaign_id, newsletter_id, persona,
            metrics.get("sends", 0), metrics.get("opens", 0), metrics.get("clicks", 0),
            metrics.get("unsubscribes", 0), metrics.get("open_rate", 0.0),
            metrics.get("click_rate", 0.0), metrics.get("unsubscribe_rate", 0.0),
            ai_summary,
        ),
    )
    aid = cur.lastrowid
    conn.commit()
    conn.close()
    return aid


def get_analytics_for_campaign(campaign_id: int) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM analytics WHERE campaign_id = ? ORDER BY persona", (campaign_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_analytics() -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """SELECT a.*, c.topic, c.blog_title FROM analytics a
           JOIN campaigns c ON a.campaign_id = c.id
           ORDER BY a.recorded_at DESC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Variant helpers ---

def create_variant(campaign_id: int, variant_type: str, content: str, title: str = None,
                   persona: str = None, revision_of: int = None) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO variants (campaign_id, variant_type, persona, title, content, revision_of)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (campaign_id, variant_type, persona, title, content, revision_of),
    )
    vid = cur.lastrowid
    conn.commit()
    conn.close()
    return vid


def select_variant(variant_id: int):
    conn = get_connection()
    # Get the variant to find its campaign and type
    row = conn.execute("SELECT campaign_id, variant_type, persona FROM variants WHERE id = ?", (variant_id,)).fetchone()
    if row:
        # Deselect siblings of the same type/persona
        conn.execute(
            "UPDATE variants SET is_selected = 0 WHERE campaign_id = ? AND variant_type = ? AND persona IS ?",
            (row["campaign_id"], row["variant_type"], row["persona"]),
        )
        conn.execute("UPDATE variants SET is_selected = 1 WHERE id = ?", (variant_id,))
    conn.commit()
    conn.close()


def get_variants(campaign_id: int, variant_type: str = None) -> list[dict]:
    conn = get_connection()
    if variant_type:
        rows = conn.execute(
            "SELECT * FROM variants WHERE campaign_id = ? AND variant_type = ? ORDER BY created_at",
            (campaign_id, variant_type),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM variants WHERE campaign_id = ? ORDER BY variant_type, persona, created_at",
            (campaign_id,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Seed mock contacts ---

MOCK_CONTACTS = [
    ("alice.designer@example.com", "Alice", "Chen", "creative_professional"),
    ("bob.illustrator@example.com", "Bob", "Martinez", "creative_professional"),
    ("carol.writer@example.com", "Carol", "Johnson", "creative_professional"),
    ("dave.founder@example.com", "Dave", "Williams", "agency_founder"),
    ("emma.ceo@example.com", "Emma", "Brown", "agency_founder"),
    ("frank.owner@example.com", "Frank", "Davis", "agency_founder"),
    ("grace.ops@example.com", "Grace", "Wilson", "operations_manager"),
    ("henry.pm@example.com", "Henry", "Taylor", "operations_manager"),
    ("iris.coordinator@example.com", "Iris", "Anderson", "operations_manager"),
]


def seed_contacts():
    for email, first, last, persona in MOCK_CONTACTS:
        upsert_contact(email, first, last, persona)
