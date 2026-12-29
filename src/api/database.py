from pathlib import Path
import sqlite3
from datetime import datetime


# ============================================================
# DATABASE PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "farmer_advisory.db"
)


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_db():
    """
    Create the SQLite database and required table.
    """

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS advisory_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            intent TEXT,
            confidence REAL,
            advisory TEXT,
            source_question TEXT,
            source_distance REAL,
            timestamp TEXT NOT NULL
        )
        """
    )

    connection.commit()
    connection.close()


# ============================================================
# SAVE ADVISORY
# ============================================================

def save_advisory(result):
    """
    Save one farmer advisory result.
    """

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO advisory_history (
            query,
            intent,
            confidence,
            advisory,
            source_question,
            source_distance,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            result.get("query"),
            result.get("intent"),
            result.get("confidence"),
            result.get("advisory"),
            result.get("source_question"),
            result.get("source_distance"),
            datetime.now().isoformat(
                timespec="seconds"
            )
        )
    )

    connection.commit()
    connection.close()


# ============================================================
# GET ADVISORY HISTORY
# ============================================================

def get_history(limit=20):
    """
    Return recent advisory records.
    """

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM advisory_history
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
    )

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# INITIALIZE WHEN IMPORTED
# ============================================================

init_db()