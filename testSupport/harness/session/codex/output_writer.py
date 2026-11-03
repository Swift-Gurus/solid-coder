"""Preserves raw and partial process output without altering failure propagation."""

from pathlib import Path

"""
solid-name: CodexSessionOutputWriter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Preserves raw process output and partial timeout diagnostics for integration sessions.
"""


class CodexSessionOutputWriter:
    def write(
        self, artifacts: Path, stdout: str | bytes | None, stderr: str | bytes | None
    ) -> None:
        for name, value in (
            ("codex-events.jsonl", stdout),
            ("codex-stderr.log", stderr),
        ):
            text = (
                value.decode("utf-8", errors="replace")
                if isinstance(value, bytes)
                else value or ""
            )
            (artifacts / name).write_text(text, encoding="utf-8")
