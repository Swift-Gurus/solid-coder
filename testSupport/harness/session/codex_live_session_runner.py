"""Coordinates isolated integration sessions through focused lifecycle capabilities."""

import sys
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: CodexLiveSessionRunner
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates isolated integration sessions and retains validated results through failure handling and cleanup.
"""


class CodexLiveSessionRunner(LiveSessionRunning):
    def __init__(
        self,
        create_artifacts: Callable[[Path, str, LiveSessionArtifactScope], Path],
        create_home: Callable[[], str],
        prepare: Callable[[Path, LiveSessionRequest], dict[str, str]],
        provision: Callable[[LiveSessionRequest, dict[str, str], Path], None],
        execute: Callable[[LiveSessionRequest, dict[str, str], Path, Path], str],
        read_result: Callable[[str, Path, Path], LiveSessionResult],
        capture: Callable[[Path, Path, float | None, bool], None],
        cleanup: Callable[[Path], None],
        clock: Callable[[], float],
    ) -> None:
        self._create_artifacts = create_artifacts
        self._create_home = create_home
        self._prepare = prepare
        self._provision = provision
        self._execute = execute
        self._read_result = read_result
        self._capture = capture
        self._cleanup = cleanup
        self._clock = clock

    def run(self, request: LiveSessionRequest) -> LiveSessionResult:
        artifacts = self._create_artifacts(
            request.plugin_root, "codex", request.artifact_scope
        )
        home = Path(self._create_home())
        result_path = artifacts / "last-message.txt"
        execution_started: float | None = None
        failure: BaseException | None = None
        try:
            environment = self._prepare(home, request)
            self._provision(request, environment, artifacts)
            execution_started = self._clock()
            event_stream = self._execute(request, environment, result_path, artifacts)
            return self._read_result(event_stream, result_path, artifacts)
        except Exception as error:
            failure = error
            raise RuntimeError(f"{error}. Artifacts: {artifacts}") from error
        finally:
            failure = failure or sys.exception()
            try:
                self._capture(home, artifacts, execution_started, failure is None)
            except Exception as capture_error:
                if failure is None:
                    raise
                failure.add_note(f"Runtime capture failed: {capture_error}")
            finally:
                self._cleanup(home)
