"""Captures real command construction without launching a Codex model."""

import json
import tomllib
from dataclasses import replace
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import patch

import hooks.support.hook_utils  # noqa: F401 — initializes health compatibility import paths.
import pytest
from health.codex.codex_command_builder import CodexCommandBuilder
from health.codex.codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)
from scoring.config_merger import ConfigMerger

from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: codex_commands
solid-category: unit-test
solid-description: Captures shared-runner and gate Codex arguments with their isolated session configuration for effective-setting regression checks.
"""


@pytest.fixture
def codex_commands(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    CodexLiveSessionRunnerFactory().make_components().configuration.write(
        home, tmp_path
    )
    config = tomllib.loads((home / "config.toml").read_text())
    destination = tmp_path / "last-message.txt"
    request = LiveSessionRequest(
        prompt="Review this fixture",
        artifact_scope=LiveSessionArtifactScope(domain="runner", scenario="arguments"),
        project_root=tmp_path,
        plugin_root=tmp_path,
        model="fixture-model",
        timeout=10,
        allowed_tools="",
        mcp_config="",
    )
    completed = CompletedProcess(
        [], 0, '{"type":"thread.started","thread_id":"fixture"}\n', ""
    )

    def capture(**overrides):
        selected_request = replace(request, **overrides)
        with patch(
            "testSupport.harness.session.codex_live_session_runner_factory.subprocess.run",
            return_value=completed,
        ) as process:
            CodexLiveSessionRunnerFactory().make_components().execution.execute(
                selected_request, {"CODEX_HOME": str(home)}, destination, tmp_path
            )
        arguments = process.call_args.args[0]
        return SimpleNamespace(
            arguments=arguments,
            settings=codex_effective_configuration(arguments, config),
        )

    workflow = capture().arguments
    gate = CodexCommandBuilder(
        model=request.model,
        mcp_config=json.dumps(
            {"mcpServers": {"fixture": {"command": "python", "args": ["server.py"]}}}
        ),
        config_argument_builder=CodexMcpConfigArgumentBuilderFactory().make(),
    ).build(destination)
    return SimpleNamespace(workflow=workflow, gate=gate, config=config, capture=capture)


"""
solid-name: codex_output_budget
solid-category: unit-test
solid-description: Reads the effective Codex output budget from session configuration and ordered CLI overrides for shared command regressions.
"""


def codex_output_budget(command, configuration):
    return codex_effective_configuration(command, configuration).get(
        "tool_output_token_limit"
    )


"""
solid-name: codex_effective_configuration
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Resolves effective child configuration from retained session settings and ordered command overrides.
"""


def codex_effective_configuration(command, configuration):
    settings = {} if "--ignore-user-config" in command else dict(configuration)
    merger = ConfigMerger()
    for index, argument in enumerate(command[:-1]):
        if argument == "-c":
            settings = merger.merge(settings, tomllib.loads(command[index + 1]))
    return settings
