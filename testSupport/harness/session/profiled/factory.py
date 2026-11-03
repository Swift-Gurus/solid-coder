"""Constructs profile-backed execution with existing loaders and runners."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.mcp.mcp_utils import McpConfigBuilder, McpConfigProfile
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_environment import (
    model_profile_environment,
)
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.execution import ProfiledLiveSessionExecution

"""
solid-name: ProfiledLiveSessionFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates profile-aware live-session execution.
"""


class ProfiledLiveSessionFactory:
    def make(
        self,
        plugin_root: Path,
        runner: LiveSessionRunning,
        config_profile: McpConfigProfile,
    ) -> Callable[
        [str | None, str, LiveSessionArtifactScope, Path, Path, str], LiveSessionResult
    ]:
        return ProfiledLiveSessionExecution(
            ModelProfileLoader(
                project_root=plugin_root, toml_loader=HookUtilsTomlLoader()
            ),
            McpConfigBuilder(profile=config_profile).build(plugin_root),
            runner,
            model_profile_environment,
        ).run
