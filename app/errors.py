"""Fail-closed error. Every stage raises this, and nothing else is caught."""

from __future__ import annotations


class FailClosed(Exception):
    """A stage refused to continue.

    code   - stable machine code, printed in the bundle and in the log
    stage  - stage number that refused
    detail - one line, no personal data
    """

    def __init__(self, code: str, stage: int, detail: str = "") -> None:
        self.code = code
        self.stage = stage
        self.detail = detail
        super().__init__(f"S{stage} {code}: {detail}")

    def as_json(self) -> dict:
        return {"code": self.code, "stage": self.stage, "detail": self.detail}
