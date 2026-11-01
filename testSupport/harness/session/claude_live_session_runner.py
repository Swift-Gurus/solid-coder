"""Launches live Claude integration sessions against the current checkout."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: ClaudeLiveSessionRunner
solid-category: adapter
solid-description: Adapts Claude Code CLI execution with checkout plugin loading, explicit MCP configuration, model selection, and validated final output.
"""


class ClaudeLiveSessionRunner(LiveSessionRunning):
    def __init__(
        self,
        artifact_directory_creator: LiveSessionArtifactDirectoryCreator | None = None,
    ) -> None:
        self._artifact_directory_creator = (
            artifact_directory_creator
            if artifact_directory_creator is not None
            else LiveSessionArtifactDirectoryCreator()
        )

    def run(self, request: LiveSessionRequest) -> LiveSessionResult:
        artifact_directory = self._artifact_directory_creator.create(
            request.plugin_root,
            "claude",
            request.artifact_scope,
        )
        try:
            command = [
                "claude",
                "-p",
                request.prompt,
                "--output-format",
                "json",
                "--model",
                request.model,
                "--allowedTools",
                request.allowed_tools,
                "--plugin-dir",
                str(request.plugin_root),
            ]
            process = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=request.timeout,
                cwd=str(request.project_root),
                stdin=subprocess.DEVNULL,
                check=False,
            )
            (artifact_directory / "claude-result.json").write_text(
                process.stdout,
                encoding="utf-8",
            )
            (artifact_directory / "claude-stderr.log").write_text(
                process.stderr,
                encoding="utf-8",
            )
            if process.returncode != 0:
                raise RuntimeError(
                    f"Claude session failed: {process.stderr or process.stdout}"
                )
            if not process.stdout:
                raise RuntimeError("Claude session returned no final output")
            return self._parse_result(process.stdout, artifact_directory)
        except subprocess.TimeoutExpired as error:
            for name, value in (
                ("claude-result.json", error.stdout),
                ("claude-stderr.log", error.stderr),
            ):
                text = (
                    value.decode("utf-8", errors="replace")
                    if isinstance(value, bytes)
                    else value or ""
                )
                (artifact_directory / name).write_text(text, encoding="utf-8")
            raise RuntimeError(f"{error}. Artifacts: {artifact_directory}") from error
        except Exception as error:
            raise RuntimeError(f"{error}. Artifacts: {artifact_directory}") from error

    def _parse_result(
        self,
        raw_output: str,
        artifact_directory: Path,
    ) -> LiveSessionResult:
        payload: object = json.loads(raw_output)
        result_event = None
        if isinstance(payload, dict):
            result_event = payload
        elif isinstance(payload, list):
            result_event = next(
                (
                    event
                    for event in reversed(payload)
                    if isinstance(event, dict) and event.get("type") == "result"
                ),
                None,
            )
        if result_event is None:
            raise RuntimeError("Claude session returned no result event")
        session_id = result_event.get("session_id", "")
        if not session_id:
            raise RuntimeError("Claude session returned no session ID")
        return LiveSessionResult(
            session_id=session_id,
            final_output=result_event.get("result", ""),
            artifact_directory=artifact_directory,
        )
