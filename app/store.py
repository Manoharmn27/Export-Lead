"""Tiny JSON store for the outreach pipeline (status, notes, follow-up date)."""

from __future__ import annotations

import json
import os
import threading
from datetime import date, datetime
from pathlib import Path

from .leads import STATUSES

MAX_NOTES = 5000


class PipelineStore:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self._lock = threading.Lock()

    def load(self) -> dict:
        with self._lock:
            return self._load_unlocked()

    def _load_unlocked(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        entries = raw.get("leads", {}) if isinstance(raw, dict) else {}
        if not isinstance(entries, dict):
            return {}
        return {str(key): value for key, value in entries.items() if isinstance(value, dict)}

    def update(self, lead_id: str, fields: dict) -> dict:
        if not isinstance(fields, dict):
            raise ValueError("Request body must be a JSON object.")

        clean: dict = {}
        if "status" in fields:
            status = str(fields["status"] or "New").strip()
            if status not in STATUSES:
                raise ValueError(f"Unknown status: {status}")
            clean["status"] = status

        if "notes" in fields:
            notes = str(fields["notes"] or "").strip()
            if len(notes) > MAX_NOTES:
                raise ValueError(f"Notes are too long (limit {MAX_NOTES} characters).")
            clean["notes"] = notes

        if "follow_up" in fields:
            follow_up = str(fields["follow_up"] or "").strip()
            if follow_up:
                try:
                    date.fromisoformat(follow_up)
                except ValueError as exc:
                    raise ValueError("Follow-up date must use YYYY-MM-DD.") from exc
            clean["follow_up"] = follow_up

        with self._lock:
            entries = self._load_unlocked()
            current = dict(entries.get(lead_id, {}))
            current.update(clean)
            current["updated_at"] = datetime.now().isoformat(timespec="seconds")
            entries[lead_id] = current

            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_name(self.path.name + ".tmp")
            temp.write_text(
                json.dumps({"leads": entries}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            os.replace(temp, self.path)
            return current
