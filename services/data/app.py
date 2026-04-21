from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "/tmp/submissions.db"))


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id TEXT PRIMARY KEY,
                title TEXT,
                description TEXT,
                poster_filename TEXT,
                status TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "poster_filename": row["poster_filename"],
        "status": row["status"],
        "note": row["note"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/submissions")
def create_submission():
    payload = request.get_json(force=True)
    submission_id = str(uuid.uuid4())
    created_at = utc_now()

    record = {
        "id": submission_id,
        "title": payload.get("title", ""),
        "description": payload.get("description", ""),
        "poster_filename": payload.get("poster_filename", ""),
        "status": "PROCESSING",
        "note": "Submission received. Background checks are running.",
        "created_at": created_at,
        "updated_at": created_at,
    }

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO submissions (
                id, title, description, poster_filename, status, note, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["id"],
                record["title"],
                record["description"],
                record["poster_filename"],
                record["status"],
                record["note"],
                record["created_at"],
                record["updated_at"],
            ),
        )

    return jsonify(record), 201


@app.get("/submissions/<submission_id>")
def get_submission(submission_id: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM submissions WHERE id = ?",
            (submission_id,),
        ).fetchone()

    if row is None:
        return jsonify({"error": "Submission not found"}), 404

    return jsonify(row_to_dict(row))


@app.patch("/submissions/<submission_id>")
def update_submission(submission_id: str):
    payload = request.get_json(force=True)
    updated_at = utc_now()

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE submissions
            SET status = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                payload["status"],
                payload["note"],
                updated_at,
                submission_id,
            ),
        )
        row = connection.execute(
            "SELECT * FROM submissions WHERE id = ?",
            (submission_id,),
        ).fetchone()

    if row is None:
        return jsonify({"error": "Submission not found"}), 404

    return jsonify(row_to_dict(row))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5002, debug=False)
