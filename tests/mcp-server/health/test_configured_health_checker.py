"""Verifies checker selection through the common prospective-review service."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

_ROOT = Path(__file__).resolve().parents[3]
for _part in (
    "",
    "health",
    "health/config",
    "health/llm",
    "health/codex",
    "gate",
    "output",
    "patch",
    "utils",
    "session",
):
    sys.path.insert(0, str(_ROOT / "mcp-server" / _part))

from code_health_check_request import CodeHealthCheckRequest
from code_health_check_service_factory import CodeHealthCheckServiceFactory
from health.config.hc_config_core import find_repository_root
from health.configured_health_checker_factory import ConfiguredHealthCheckerFactory
from health_check_outcome import HealthCheckOutcome
from source.repository_target_resolver import RepositoryTargetResolver

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

"""
solid-name: TestConfiguredHealthChecker
solid-category: unit-test
solid-spec: [SPEC-050]
solid-description: Verifies one configured construction point selects matching checker capabilities and preserves prospective input.
"""


class TestConfiguredHealthChecker:
    @pytest.fixture(autouse=True)
    def repository(self, tmp_path):
        GitWorkingTreeFixture(tmp_path).initialize()
        self.root = tmp_path
        self.targets = RepositoryTargetResolver(find_repository_root)

    @pytest.mark.parametrize("mode", ["legacy", "workflow"])
    def test_selects_matching_checker_and_tools(self, tmp_path, monkeypatch, mode):
        monkeypatch.setenv("SOLID_CODER_SESSION_TYPE", "review")
        config_dir = tmp_path / ".solid-coder"
        config_dir.mkdir()
        (config_dir / "config.toml").write_text(
            f'[feature_flags]\nhealth_check_mode = "{mode}"\n'
            '[llm]\nbackend = "codex"\nmodel = "gpt-5.6-terra"\ntimeout = 123\n',
        )
        request = CodeHealthCheckRequest(
            content="final class Prospective {}",
            path=str(tmp_path / "New.swift"),
            language="Swift",
            parent_session_id="parent-123",
            cwd=str(tmp_path),
        )
        with (
            patch(
                "health.configured_health_checker_factory.LegacyHealthCheckerFactory"
            ) as legacy,
            patch(
                "health.configured_health_checker_factory.WorkflowHealthCheckerFactory"
            ) as workflow,
            patch("health.configured_health_checker_factory.GateLogger") as gate_logger,
        ):
            selected = legacy if mode == "legacy" else workflow
            other = workflow if mode == "legacy" else legacy
            selected.return_value.make.return_value.check.return_value = (
                [] if mode == "legacy" else HealthCheckOutcome()
            )
            service = CodeHealthCheckServiceFactory().make(
                checker_factory=ConfiguredHealthCheckerFactory(plugin_root=_ROOT),
                targets=self.targets,
                current_directory=lambda: self.root,
            )
            assert service.check(request) == HealthCheckOutcome()
            session_type = os.environ.get("SOLID_CODER_SESSION_TYPE")
            assert session_type == "review"
            other.assert_not_called()
            construction = selected.call_args.kwargs
            assert construction["strategy"].session_type == (
                "health_check" if mode == "legacy" else "workflow"
            )
            assert construction["config"].llm.model == "gpt-5.6-terra"
            assert construction["config"].llm.timeout == 123
            servers = json.loads(construction["mcp_config"])["mcpServers"]
            assert set(servers) == (
                {"docs", "pipeline"}
                if mode == "legacy"
                else {"solid-coder-flow-engine"}
            )
            selected.return_value.make.assert_called_once_with(request)
            selected.return_value.make.return_value.check.assert_called_once_with(
                request.content,
                request.path,
                "Swift",
                "parent-123",
                patch_context=None,
                principle_names=[],
            )
            audit = gate_logger.return_value.log.call_args.args[0]
            assert f"health_check_mode={mode}" in audit
            assert "backend=codex model=gpt-5.6-terra" in audit
            assert f"target={request.path}" in audit
            assert (
                f"source_sha256={sha256(request.content.encode('utf-8')).hexdigest()}"
                in audit
            )
            assert not Path(request.path).exists()

    def test_checker_failure_is_not_a_successful_empty_review(self):
        checker_factory = MagicMock()
        checker_factory.make.return_value.check.return_value = None
        service = CodeHealthCheckServiceFactory().make(
            checker_factory=checker_factory,
            targets=self.targets,
            current_directory=lambda: self.root,
        )
        with pytest.raises(RuntimeError, match="no result"):
            service.check(
                CodeHealthCheckRequest(
                    content="class Example {}",
                    path=str(self.root / "Example.swift"),
                    language="Swift",
                    parent_session_id="parent",
                )
            )

    def test_selected_checker_error_does_not_retry(self):
        checker_factory = MagicMock()
        checker = checker_factory.make.return_value
        checker.check.side_effect = TimeoutError("review timed out")
        service = CodeHealthCheckServiceFactory().make(
            checker_factory=checker_factory,
            targets=self.targets,
            current_directory=lambda: self.root,
        )
        with pytest.raises(TimeoutError, match="review timed out"):
            service.check(
                CodeHealthCheckRequest(
                    content="class Example {}",
                    path=str(self.root / "Example.swift"),
                    language="Swift",
                    parent_session_id="parent",
                )
            )
        assert checker_factory.make.call_count == 1
        assert checker.check.call_count == 1

    @pytest.mark.parametrize(
        "target", ["../Outside.swift", "../project-sibling/Outside.swift"]
    )
    def test_escape_is_rejected_before_checker_construction(self, target):
        factory = MagicMock()
        service = CodeHealthCheckServiceFactory().make(
            checker_factory=factory,
            targets=self.targets,
            current_directory=lambda: self.root,
        )
        request = CodeHealthCheckRequest(
            content="struct Outside {}",
            path=target,
            language="Swift",
            parent_session_id="parent",
        )

        with pytest.raises(ValueError, match="outside repository"):
            service.check(request)

        factory.make.assert_not_called()

    def test_relative_target_uses_explicit_repository_root_from_nested_cwd(self):
        nested = self.root / "Sources"
        nested.mkdir()
        factory = MagicMock()
        factory.make.return_value.check.return_value = HealthCheckOutcome()
        service = CodeHealthCheckServiceFactory().make(
            checker_factory=factory,
            targets=self.targets,
            current_directory=lambda: self.root.parent,
        )
        request = CodeHealthCheckRequest(
            content="struct New {}",
            path="New.swift",
            language="Swift",
            parent_session_id="parent",
            cwd=str(nested),
        )

        service.check(request)

        normalized = factory.make.call_args.args[0]
        assert normalized.path == str(self.root / "New.swift")
        assert normalized.cwd == str(nested)
