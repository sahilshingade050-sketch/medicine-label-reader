"""Local SQLite database that stores medicine information.

Each row holds: name, aliases (other spellings), ideal dose, overdose effect, source.
The database file is created automatically from data/medicines_seed.csv on first run.
"""
import csv
import sqlite3

from config import DATABASE_PATH, SEED_CSV_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS medicines (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE COLLATE NOCASE,
    aliases         TEXT NOT NULL DEFAULT '',
    ideal_dose      TEXT NOT NULL,
    overdose_effect TEXT NOT NULL,
    source          TEXT NOT NULL DEFAULT ''
);
"""


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the table and load the seed data if the table is empty."""
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        count = conn.execute("SELECT COUNT(*) FROM medicines").fetchone()[0]
        if count == 0 and SEED_CSV_PATH.exists():
            with open(SEED_CSV_PATH, newline="", encoding="utf-8") as f:
                rows = [
                    (
                        r["name"].strip(),
                        r.get("aliases", "").strip(),
                        r["ideal_dose"].strip(),
                        r["overdose_effect"].strip(),
                        r.get("source", "").strip(),
                    )
                    for r in csv.DictReader(f)
                    if r.get("name", "").strip()
                ]
            conn.executemany(
                "INSERT INTO medicines (name, aliases, ideal_dose, overdose_effect, source) "
                "VALUES (?, ?, ?, ?, ?)",
                rows,
            )


def get_all_medicines():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM medicines ORDER BY name").fetchall()
    return [dict(r) for r in rows]


def upsert_medicine(name, aliases, ideal_dose, overdose_effect, source=""):
    """Add a new medicine, or update it if one with the same name exists."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO medicines (name, aliases, ideal_dose, overdose_effect, source)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                aliases = excluded.aliases,
                ideal_dose = excluded.ideal_dose,
                overdose_effect = excluded.overdose_effect,
                source = excluded.source
            """,
            (name.strip(), aliases.strip(), ideal_dose.strip(), overdose_effect.strip(), source.strip()),
        )


def delete_medicine(medicine_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))
