"""Collects case timing and existing captured-session usage without model calls."""

import json
import time
import uuid
from contextvars import ContextVar
from pathlib import Path

from pydantic import ValidationError

from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.codex.transcript.codex_transcript_token_event import (
    CodexTranscriptTokenEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_token_usage_reader import (
    CodexTranscriptTokenUsageReader,
)

_ARTIFACTS: ContextVar[list[Path] | None] = ContextVar(
    "live_case_artifacts", default=None
)


def record_artifact_directory(path: Path) -> None:
    directories = _ARTIFACTS.get()
    if directories is not None and path not in directories:
        directories.append(path)


# solid-name: LiveCaseMeasurements
# solid-category: test-support
# solid-description: Reports elapsed case time, selected model, captured-session tokens and model responses on success and failure, preserving unavailable measurements explicitly and deduplicating copied transcripts.
class LiveCaseMeasurements:
    def __init__(self, case_id, profile, artifact_root: Path) -> None:
        self.case_id = case_id
        self.profile = profile
        self.path = artifact_root / uuid.uuid4().hex / "case-metrics.json"
        self.directories: list[Path] = []
        self.status = "running"
        self.data = {}

    def __enter__(self):
        self._started = time.perf_counter()
        self._token = _ARTIFACTS.set(self.directories)
        return self

    def __exit__(self, error_type, error, traceback):
        elapsed = time.perf_counter() - self._started
        _ARTIFACTS.reset(self._token)
        sessions = []
        capture_errors = []
        try:
            sessions = self._sessions()
        except (OSError, ValueError) as failure:
            capture_errors.append(str(failure))
        available = bool(sessions) and all(
            session["token_usage"] is not None for session in sessions
        )
        keys = [name for name in CodexTokenUsage.model_fields if name != "available"]
        usage = {
            key: sum(
                session["token_usage"][key]
                for session in sessions
                if session["token_usage"] is not None
            )
            for key in keys
        }
        turns_available = bool(sessions) and all(
            session["model_turns"] is not None for session in sessions
        )
        self.data = {
            "case_id": self.case_id,
            "profile": str(self.profile.profile_path),
            "backend": self.profile.llm["backend"],
            "model": self.profile.llm["model"],
            "elapsed_seconds": elapsed,
            "time_scope": "case execution and cleanup; excludes collection",
            "usage_scope": "captured sessions; incomplete captures remain a harness defect",
            "token_usage": usage if available else None,
            "partial_token_usage": usage if sessions and not available else None,
            "model_turns": sum(session["model_turns"] for session in sessions)
            if turns_available
            else None,
            "sessions": sessions,
            "artifact_directories": list(map(str, self.directories)),
            "capture_errors": capture_errors,
            "unavailable_reason": None
            if available and turns_available
            else "No complete captured session usage/turn evidence; no zero was inferred.",
        }
        self.save()

    def save(self):
        self.data["status"] = self.status
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2) + "\n")

    def summary(self) -> str:
        tokens = self.data.get("token_usage")
        return (
            f"LIVE {self.status} {self.case_id} model={self.profile.llm['backend']}/{self.profile.llm['model']} "
            f"tokens={tokens['total_tokens'] if tokens else 'unavailable'} "
            f"model_turns={self.data.get('model_turns') if self.data.get('model_turns') is not None else 'unavailable'} "
            f"time={self.data['elapsed_seconds']:.3f}s metrics={self.path}"
        )

    def _sessions(self):
        transcripts = {}
        claude = {}
        for directory in self.directories:
            for path in directory.rglob("*.jsonl"):
                if path.name.startswith("rollout-"):
                    previous = transcripts.get(path.name)
                    if (
                        previous is None
                        or path.stat().st_size > previous.stat().st_size
                    ):
                        transcripts[path.name] = path
            for path in directory.rglob("claude-result.json"):
                raw = json.loads(path.read_text())
                result = (
                    raw
                    if isinstance(raw, dict)
                    else next(
                        (
                            event
                            for event in reversed(raw)
                            if event.get("type") == "result"
                        ),
                        {},
                    )
                )
                session_id = result.get("session_id")
                if session_id:
                    claude[session_id] = (path, result)
        sessions = [self._codex_session(path) for path in transcripts.values()]
        for session_id, (path, result) in claude.items():
            raw = result.get("usage")
            usage = None
            if (
                isinstance(raw, dict)
                and {"input_tokens", "output_tokens"} <= raw.keys()
            ):
                cached = raw.get("cache_read_input_tokens", 0)
                written = raw.get("cache_creation_input_tokens", 0)
                input_tokens = raw.get("input_tokens", 0) + cached + written
                output_tokens = raw.get("output_tokens", 0)
                usage = CodexTokenUsage(
                    input_tokens=input_tokens,
                    cached_input_tokens=cached,
                    cache_write_input_tokens=written,
                    output_tokens=output_tokens,
                    reasoning_output_tokens=0,
                    total_tokens=input_tokens + output_tokens,
                ).model_dump(exclude={"available"})
            sessions.append(
                {
                    "session_id": session_id,
                    "artifact": str(path),
                    "token_usage": usage,
                    "native_usage": raw,
                    "model_turns": result.get("num_turns"),
                    "model_turns_source": "CLI num_turns",
                }
            )
        return sessions

    def _codex_session(self, path):
        usage = CodexTranscriptTokenUsageReader().read(path)
        turns = 0
        previous = None
        for line in path.read_text().splitlines():
            try:
                event = CodexTranscriptTokenEvent.model_validate_json(line)
            except ValidationError:
                continue
            if (
                event.event_type == "token_count"
                and event.total_usage is not None
                and event.total_usage.total_tokens > 0
            ):
                current = event.total_usage.model_dump()
                if current != previous:
                    turns += 1
                    previous = current
        return {
            "artifact": str(path),
            "token_usage": usage.model_dump(exclude={"available"})
            if usage.available
            else None,
            "model_turns": turns if usage.available else None,
            "model_turns_source": "distinct cumulative token-usage updates",
        }
