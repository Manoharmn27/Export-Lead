"""Persistent SQLite store, hash-chained audit ledger, and local WORM custody.

Zero external dependencies: uses Python 3 stdlib sqlite3 + pathlib.
"""

from __future__ import annotations

import json
import os
import pathlib
import sqlite3
import stat
import threading
from datetime import datetime, timezone

from .canon import canon_json, sha256_hex


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class GateStorage:
    """Thread-safe durable storage for lots, WORM blobs, ledger events, and kill switch."""

    def __init__(self, db_path: pathlib.Path, worm_dir: pathlib.Path) -> None:
        self.db_path = pathlib.Path(db_path)
        self.worm_dir = pathlib.Path(worm_dir)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.worm_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock, self._conn:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS lots (
                    lot_id TEXT PRIMARY KEY,
                    stage INTEGER NOT NULL,
                    lifecycle TEXT NOT NULL,
                    token TEXT,
                    updated_utc TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    bundle_json TEXT
                );
                CREATE TABLE IF NOT EXISTS worm_objects (
                    object_lock_id TEXT PRIMARY KEY,
                    lot_id TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    retained_until TEXT NOT NULL,
                    byte_len INTEGER NOT NULL,
                    disk_path TEXT NOT NULL,
                    locked_utc TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS ledger_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts_utc TEXT NOT NULL,
                    lot_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL,
                    sig TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quarantine_incidents (
                    incident_id TEXT PRIMARY KEY,
                    ts_utc TEXT NOT NULL,
                    zone TEXT NOT NULL,
                    scope TEXT NOT NULL,
                    duration_hours INTEGER NOT NULL,
                    expires_utc TEXT NOT NULL,
                    appeal_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    violations_json TEXT NOT NULL,
                    resolution_note TEXT
                );
                CREATE TABLE IF NOT EXISTS system_state (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL
                );
                """
            )

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ------------------------------------------------------------------ lots
    def save_lot(
        self,
        *,
        lot_id: str,
        stage: int,
        lifecycle: str,
        token: str | None,
        state: dict,
        bundle: dict | None,
    ) -> None:
        now = _utc_now()
        state_str = json.dumps(state, sort_keys=True)
        bundle_str = json.dumps(bundle, sort_keys=True) if bundle is not None else None
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO lots (lot_id, stage, lifecycle, token, updated_utc, state_json, bundle_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(lot_id) DO UPDATE SET
                    stage = excluded.stage,
                    lifecycle = excluded.lifecycle,
                    token = excluded.token,
                    updated_utc = excluded.updated_utc,
                    state_json = excluded.state_json,
                    bundle_json = excluded.bundle_json
                """,
                (lot_id, stage, lifecycle, token, now, state_str, bundle_str),
            )

    def load_all_lots(self) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT lot_id, stage, lifecycle, token, updated_utc, state_json, bundle_json "
                "FROM lots ORDER BY updated_utc DESC"
            ).fetchall()
        out = []
        for r in rows:
            out.append({
                "lot_id": r["lot_id"],
                "stage": r["stage"],
                "lifecycle": r["lifecycle"],
                "token": r["token"],
                "updated_utc": r["updated_utc"],
                "state": json.loads(r["state_json"]),
                "bundle": json.loads(r["bundle_json"]) if r["bundle_json"] else None,
            })
        return out

    # ------------------------------------------------------------------ WORM
    def lock_worm_object(
        self,
        *,
        object_lock_id: str,
        lot_id: str,
        data: bytes,
        mode: str,
        retained_until: str,
    ) -> dict:
        digest = sha256_hex(data)
        with self._lock:
            existing = self._conn.execute(
                "SELECT * FROM worm_objects WHERE object_lock_id = ?",
                (object_lock_id,),
            ).fetchone()
            if existing is not None:
                if existing["sha256"] != digest:
                    raise ValueError("WORM_OBJECT_IMMUTABLE: different bytes for same object_lock_id")
                return dict(existing)

            safe_lot = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in lot_id)
            target_dir = self.worm_dir / safe_lot
            target_dir.mkdir(parents=True, exist_ok=True)
            file_path = target_dir / f"{digest}.bin"
            if not file_path.exists():
                file_path.write_bytes(data)
                try:
                    os.chmod(file_path, stat.S_IREAD)
                except OSError:
                    pass

            now = _utc_now()
            with self._conn:
                self._conn.execute(
                    """
                    INSERT INTO worm_objects
                        (object_lock_id, lot_id, sha256, mode, retained_until, byte_len, disk_path, locked_utc)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (object_lock_id, lot_id, digest, mode, retained_until, len(data), str(file_path), now),
                )
            return {
                "object_lock_id": object_lock_id,
                "lot_id": lot_id,
                "sha256": digest,
                "mode": mode,
                "retained_until": retained_until,
                "byte_len": len(data),
                "disk_path": str(file_path),
                "locked_utc": now,
            }

    def list_worm_objects(self, lot_id: str | None = None) -> list[dict]:
        with self._lock:
            if lot_id:
                rows = self._conn.execute(
                    "SELECT * FROM worm_objects WHERE lot_id = ? ORDER BY locked_utc DESC",
                    (lot_id,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM worm_objects ORDER BY locked_utc DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------ ledger
    def append_ledger(
        self,
        *,
        lot_id: str,
        event_type: str,
        actor: str,
        payload: dict,
        signer=None,
    ) -> dict:
        ts = _utc_now()
        payload_bytes = canon_json(payload)
        payload_str = payload_bytes.decode("utf-8")
        with self._lock:
            last = self._conn.execute(
                "SELECT event_hash FROM ledger_events ORDER BY id DESC LIMIT 1"
            ).fetchone()
            prev_hash = last["event_hash"] if last else ("0" * 64)
            event_hash = sha256_hex(
                canon_json({
                    "ts_utc": ts,
                    "lot_id": lot_id,
                    "event_type": event_type,
                    "actor": actor,
                    "payload": payload,
                    "prev_hash": prev_hash,
                })
            )
            sig = signer.sign(event_hash.encode("ascii")) if signer is not None else "unsigned"
            with self._conn:
                cur = self._conn.execute(
                    """
                    INSERT INTO ledger_events
                        (ts_utc, lot_id, event_type, actor, payload_json, prev_hash, event_hash, sig)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (ts, lot_id, event_type, actor, payload_str, prev_hash, event_hash, sig),
                )
                row_id = cur.lastrowid
        return {
            "id": row_id,
            "ts_utc": ts,
            "lot_id": lot_id,
            "event_type": event_type,
            "actor": actor,
            "payload": payload,
            "prev_hash": prev_hash,
            "event_hash": event_hash,
            "sig": sig,
        }

    def list_ledger(self, limit: int = 80) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, ts_utc, lot_id, event_type, actor, payload_json, prev_hash, event_hash, sig "
                "FROM ledger_events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "ts_utc": r["ts_utc"],
                "lot_id": r["lot_id"],
                "event_type": r["event_type"],
                "actor": r["actor"],
                "payload": json.loads(r["payload_json"]),
                "prev_hash": r["prev_hash"],
                "event_hash": r["event_hash"],
                "sig": r["sig"],
            }
            for r in rows
        ]

    # ------------------------------------------------------------ quarantine
    def record_incident(self, incident: dict) -> dict:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO quarantine_incidents
                    (incident_id, ts_utc, zone, scope, duration_hours, expires_utc,
                     appeal_path, status, violations_json, resolution_note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    incident["incident_id"],
                    incident["created_utc"],
                    incident["zone"],
                    incident["scope"],
                    incident["duration_hours"],
                    incident["expires_utc"],
                    incident["appeal_path"],
                    incident["status"],
                    json.dumps(incident["violations"]),
                    None,
                ),
            )
        return incident

    def resolve_incident(self, incident_id: str, note: str) -> dict | None:
        with self._lock, self._conn:
            cur = self._conn.execute(
                "UPDATE quarantine_incidents SET status = 'APPEAL_CLEARED', resolution_note = ? WHERE incident_id = ?",
                (note, incident_id),
            )
            if cur.rowcount == 0:
                return None
            row = self._conn.execute(
                "SELECT * FROM quarantine_incidents WHERE incident_id = ?",
                (incident_id,),
            ).fetchone()
        return self._row_to_incident(row) if row else None

    def list_incidents(self) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM quarantine_incidents ORDER BY ts_utc DESC"
            ).fetchall()
        return [self._row_to_incident(r) for r in rows]

    @staticmethod
    def _row_to_incident(r: sqlite3.Row) -> dict:
        return {
            "incident_id": r["incident_id"],
            "created_utc": r["ts_utc"],
            "zone": r["zone"],
            "scope": r["scope"],
            "duration_hours": r["duration_hours"],
            "expires_utc": r["expires_utc"],
            "appeal_path": r["appeal_path"],
            "status": r["status"],
            "violations": json.loads(r["violations_json"]),
            "resolution_note": r["resolution_note"],
        }

    # ---------------------------------------------------------- system state
    def get_state(self, key: str, default=None):
        with self._lock:
            row = self._conn.execute(
                "SELECT value_json FROM system_state WHERE key = ?", (key,)
            ).fetchone()
        if row is None:
            return default
        return json.loads(row["value_json"])

    def set_state(self, key: str, value) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO system_state (key, value_json) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json
                """,
                (key, json.dumps(value, sort_keys=True)),
            )
