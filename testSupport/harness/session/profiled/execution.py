"""Executes requests using the selected profile and existing session runner."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

from testSupport.harness.principle.interfaces import ModelProfileLoading
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: ProfiledLiveSessionExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Executes live sessions using the selected model profile and restores the profile environment afterward.
"""


class ProfiledLiveSessionExecution:
    def __init__(
        self,
        profiles: ModelProfileLoading,
        mcp_config: str,
        runner: LiveSessionRunning,
        environment: Callable[[Path | None], AbstractContextManager],
    ) -> None:
        self._profiles = profiles
        self._mcp_config = mcp_config
        self._runner = runner
        self._environment = environment

    def run(
        self,
        profile_name: str | None,
        prompt: str,
        artifact_scope: LiveSessionArtifactScope,
        project_root: Path,
        plugin_root: Path,
        allowed_tools: str,
    ) -> LiveSessionResult:
        profile = self._profiles.load(profile_name)
        request = LiveSessionRequest(
            prompt=prompt,
            artifact_scope=artifact_scope,
            project_root=project_root,
            plugin_root=plugin_root,
            model=profile.llm["model"],
            timeout=profile.llm["timeout"],
            allowed_tools=allowed_tools,
            mcp_config=self._mcp_config,
            tool_output_token_limit=profile.llm["tool_output_token_limit"],
        )
        with self._environment(profile.profile_path):
            return self._runner.run(request)
