"""Coordinates local provider and real-client transport evidence collection."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

from codex_tool_output.captured_run import CapturedCodexTransport
from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: LoopbackTransportSession
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates real-client transport checks against a bounded local scripted provider.
"""


class LoopbackTransportSession:
    def __init__(
        self,
        artifacts: Callable[[str], Path],
        prepare: Callable[[Path, int], tuple[LiveSessionRequest, dict[str, str]]],
        provider: Callable[[Path, bool], AbstractContextManager[str]],
        command: Callable[..., list[str]],
        execute: Callable[..., None],
        record_command: Callable[[Path, list[str]], None],
        read: Callable[[Path], CapturedCodexTransport],
    ) -> None:
        self._artifacts = artifacts
        self._prepare = prepare
        self._provider = provider
        self._command = command
        self._execute = execute
        self._record_command = record_command
        self._read = read

    def run(
        self,
        launcher: str,
        wrapped: bool = False,
        limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
        global_limit: int | None = None,
    ) -> CapturedCodexTransport:
        artifacts = self._artifacts(
            f"{launcher}-{'wrapped' if wrapped else 'direct'}-{limit}"
        )
        print(f"\nOffline transport artifacts: {artifacts}", flush=True)
        request, environment = self._prepare(artifacts, limit)
        result_path = artifacts / "last-message.txt"
        with self._provider(artifacts, wrapped) as url:
            command = self._command(
                launcher, request, result_path, url, wrapped, global_limit
            )
            self._record_command(artifacts, command)
            self._execute(command, request, environment, result_path, artifacts)
        return self._read(artifacts)
