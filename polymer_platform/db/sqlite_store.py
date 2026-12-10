from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from polymer_platform.config import get_database_path

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

MATERIAL_COLUMNS = (
    "name", "category", "formula", "smiles", "molecular_weight",
    "oh_equivalent", "nco_equivalent", "source", "notes",
)
INSERT_MATERIAL = f"""
    INSERT INTO materials ({", ".join(MATERIAL_COLUMNS)})
    VALUES ({", ".join("?" for _ in MATERIAL_COLUMNS)})
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(get_database_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_database() -> None:
    get_database_path().parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with closing(get_connection()) as conn:
        conn.executescript(f"BEGIN;\n{schema}\nCOMMIT;")


def _insert_material(conn: sqlite3.Connection, material: dict) -> int:
    cursor = conn.execute(INSERT_MATERIAL, tuple(material.get(column) for column in MATERIAL_COLUMNS))
    return cursor.lastrowid


def insert_material(material: dict) -> int:
    with closing(get_connection()) as conn, conn:
        return _insert_material(conn, material)


def insert_seed_materials(materials: list[dict]) -> list[int]:
    init_database()
    with closing(get_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        ids = []
        for material in materials:
            row = conn.execute(
                "SELECT id FROM materials WHERE name = ? AND source = ? ORDER BY id LIMIT 1",
                (material["name"], material["source"]),
            ).fetchone()
            ids.append(row["id"] if row else _insert_material(conn, material))
        return ids


def list_materials() -> list[dict]:
    with closing(get_connection()) as conn:
        rows = conn.execute("SELECT * FROM materials ORDER BY id").fetchall()
    return [dict(row) for row in rows]


def insert_experiment(record: dict) -> int:
    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO experiments (
                project_name, material_name, property_name,
                measured_value, predicted_value, error_value,
                uncertainty, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.get("project_name"),
                record.get("material_name"),
                record.get("property_name"),
                record.get("measured_value"),
                record.get("predicted_value"),
                record.get("error_value"),
                record.get("uncertainty"),
                record.get("notes"),
            ),
        )
        return cursor.lastrowid


def list_experiments() -> list[dict]:
    with closing(get_connection()) as conn:
        rows = conn.execute("SELECT * FROM experiments ORDER BY id").fetchall()
    return [dict(row) for row in rows]
