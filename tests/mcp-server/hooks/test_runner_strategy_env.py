"""
solid-description: Verifies that runners are correctly selected and the execution environment is properly initialized.
solid-category: unit-test
"""

import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

from code_health_check import CodeHealthCheck
from code_health_check_service_factory import CodeHealthCheckServiceFactory
from configured_health_checker_factory import ConfiguredHealthCheckerFactory
from hc_runner_factory import (
    ClaudeRunnerStrategy,
    CodexRunnerStrategy,
    LocalRunnerStrategy,
    select_strategy,
)
from health.config.hc_config_core import find_repository_root
from health_check_outcome import HealthCheckOutcome
from llm_config import LlmConfig
from solid_coder_config import SolidCoderConfig
from source.repository_target_resolver import RepositoryTargetResolver

_ENV_KEY = "SOLID_CODER_SESSION_TYPE"
_EXPECTED = "health_check"


def _config(
    backend="claude", model="", host="http://localhost:8080", timeout=300, codex_home=""
):
    return SolidCoderConfig(
        llm=LlmConfig(
            backend=backend,
            model=model,
            host=host,
            timeout=timeout,
            codex_home=codex_home,
        )
    )


def _clear_env():
    os.environ.pop(_ENV_KEY, None)


class TestStrategyApplyEnv(unittest.TestCase):
    """Each strategy sets SOLID_CODER_SESSION_TYPE when apply_env() is called."""

    def setUp(self):
        _clear_env()

    def tearDown(self):
        _clear_env()

    def test_claude_strategy_sets_session_type(self):
        ClaudeRunnerStrategy().apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)

    def test_local_strategy_sets_session_type(self):
        LocalRunnerStrategy(host="http://localhost:8080", model="local").apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)

    def test_codex_strategy_sets_session_type(self):
        CodexRunnerStrategy(
            model="", timeout=300, runner_factory=MagicMock()
        ).apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)

    def test_env_not_set_before_apply_env(self):
        self.assertIsNone(os.environ.get(_ENV_KEY))


class TestSelectStrategy(unittest.TestCase):
    """select_strategy() returns the right class per backend config."""

    def tearDown(self):
        _clear_env()

    def test_claude_backend_returns_claude_strategy(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="claude"),
        ):
            self.assertIsInstance(select_strategy(), ClaudeRunnerStrategy)

    def test_local_backend_returns_local_strategy(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="local", model="local"),
        ):
            self.assertIsInstance(select_strategy(), LocalRunnerStrategy)

    def test_codex_backend_returns_codex_strategy(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="codex"),
        ):
            self.assertIsInstance(select_strategy(), CodexRunnerStrategy)

    def test_select_strategy_apply_env_sets_health_check_for_claude(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="claude"),
        ):
            select_strategy().apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)

    def test_select_strategy_apply_env_sets_health_check_for_local(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="local", model="local"),
        ):
            select_strategy().apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)

    def test_select_strategy_apply_env_sets_health_check_for_codex(self):
        with patch(
            "hc_config.SolidCoderConfigLoader.load",
            return_value=_config(backend="codex"),
        ):
            select_strategy().apply_env()
        self.assertEqual(os.environ.get(_ENV_KEY), _EXPECTED)


class TestCodeHealthCheckScopesEnv(unittest.TestCase):
    """CodeHealthCheck scopes the selected session identity for every backend."""

    def setUp(self):
        _clear_env()

    def tearDown(self):
        _clear_env()

    def _run_check_with_backend(self, backend: str):
        codex_runner_mock = MagicMock()
        with (
            patch(
                "hc_config.SolidCoderConfigLoader.load",
                return_value=_config(backend=backend),
            ),
            patch(
                "configured_health_checker_factory.SolidCoderConfigLoader.load",
                return_value=_config(backend=backend),
            ),
            patch(
                "configured_health_checker_factory.WorkflowHealthCheckerFactory"
            ) as workflow_factory,
            patch("configured_health_checker_factory.GateLogger"),
            patch(
                "local_runner_strategy.make_llama_server_runner",
                return_value=MagicMock(),
            ),
            patch(
                "codex_runner_factory.CodexRunnerFactory.make",
                return_value=codex_runner_mock,
            ),
        ):
            workflow_factory.return_value.make.return_value.check.return_value = (
                HealthCheckOutcome()
            )
            CodeHealthCheck(
                CodeHealthCheckServiceFactory().make(
                    checker_factory=ConfiguredHealthCheckerFactory(
                        plugin_root=Path(__file__).resolve().parents[3],
                    ),
                    targets=RepositoryTargetResolver(find_repository_root),
                    current_directory=lambda: Path(__file__).resolve().parents[3],
                )
            ).check("content", "f.swift", "Swift", "sid")
            self.assertEqual(
                workflow_factory.call_args.kwargs["strategy"].session_type,
                "workflow",
            )

    def test_claude_backend_restores_session_type(self):
        self._run_check_with_backend("claude")
        self.assertIsNone(os.environ.get(_ENV_KEY))

    def test_local_backend_restores_session_type(self):
        self._run_check_with_backend("local")
        self.assertIsNone(os.environ.get(_ENV_KEY))

    def test_codex_backend_restores_session_type(self):
        self._run_check_with_backend("codex")
        self.assertIsNone(os.environ.get(_ENV_KEY))

    def test_env_not_set_before_check(self):
        self.assertIsNone(os.environ.get(_ENV_KEY))


if __name__ == "__main__":
    unittest.main()
