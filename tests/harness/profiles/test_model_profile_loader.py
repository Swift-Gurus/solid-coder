"""
solid-name: TestModelProfileLoader
solid-category: unit-test
solid-spec: [SPEC-014]
solid-description: Verifies correct resolution of named model profiles, appropriate error handling for unknown profiles, and fallback to project-level configuration when no model name is provided.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from _path_bootstrap import ensure_on_path

_HERE = Path(__file__).resolve().parents[3] / "tests/harness"
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_HARNESS_DIR = Path(__file__).resolve().parents[3] / "testSupport/harness"

_HOOKS_DIR = _PROJECT_ROOT / "hooks"
ensure_on_path(
    _HARNESS_DIR, _HERE, _HOOKS_DIR, _PROJECT_ROOT / "mcp-server" / "health" / "config"
)

from hooks.support.hook_utils import load_toml
from llm_config import LlmConfig
from solid_coder_paths import CONFIG_DIR, CONFIG_LOCAL_TOML

from testSupport.harness.principle.interfaces import TomlLoading
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader


class FakeTomlLoader(TomlLoading):
    def __init__(self, data_by_path: dict[str, dict] | None = None) -> None:
        self._data = data_by_path or {}

    def load_toml(self, path: Path) -> dict:
        return self._data.get(str(path), {})


class TestModelProfileLoader(unittest.TestCase):
    def test_repository_codex_profiles_are_pinned_to_terra(self):
        profiles = (
            Path(__file__).resolve().parents[3]
            / "testSupport/harness/models/codex.toml",
        )
        for profile_path in profiles:
            with self.subTest(profile=profile_path):
                llm = load_toml(profile_path)["llm"]
                self.assertEqual(llm["backend"], "codex")
                self.assertEqual(llm["model"], "gpt-5.6-terra")
                self.assertEqual(llm["timeout"], 1000)

    def test_named_profile_returns_model_profile_with_llm_data(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            models_dir = root / "testSupport/harness/models"
            models_dir.mkdir(parents=True)
            qwen_toml = models_dir / "qwen.toml"
            qwen_toml.touch()
            loader = FakeTomlLoader(
                {str(qwen_toml): {"llm": {"backend": "qwen"}, "inference": {}}}
            )
            profile = ModelProfileLoader(root, loader).load("qwen")
            self.assertEqual(profile.output_dir_name, "qwen")
            self.assertEqual(profile.llm.get("backend"), "qwen")

    def test_missing_named_profile_raises(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "testSupport/harness/models").mkdir(parents=True)
            loader = FakeTomlLoader()
            with self.assertRaises(RuntimeError):
                ModelProfileLoader(root, loader).load("unknown")

    def test_no_model_name_uses_project_toml_backend_as_output_dir(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            claude_dir = root / CONFIG_DIR
            claude_dir.mkdir()
            project_toml = claude_dir / CONFIG_LOCAL_TOML
            project_toml.touch()
            loader = FakeTomlLoader(
                {str(project_toml): {"llm": {"backend": "claude"}, "inference": {}}}
            )
            profile = ModelProfileLoader(root, loader).load(None)
            self.assertEqual(profile.output_dir_name, "claude")

    def test_named_profile_missing_timeout_defaults_to_production_llm_config_timeout(
        self,
    ):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            models_dir = root / "testSupport/harness/models"
            models_dir.mkdir(parents=True)
            claude_toml = models_dir / "claude.toml"
            claude_toml.touch()
            loader = FakeTomlLoader(
                {str(claude_toml): {"llm": {"backend": "claude"}, "inference": {}}}
            )

            profile = ModelProfileLoader(root, loader).load("claude")

            self.assertEqual(profile.llm["timeout"], LlmConfig().timeout)

    def test_named_profile_explicit_timeout_is_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            models_dir = root / "testSupport/harness/models"
            models_dir.mkdir(parents=True)
            codex_toml = models_dir / "codex.toml"
            codex_toml.touch()
            loader = FakeTomlLoader(
                {
                    str(codex_toml): {
                        "llm": {"backend": "codex", "timeout": 300},
                        "inference": {},
                    }
                }
            )

            profile = ModelProfileLoader(root, loader).load("codex")

            self.assertEqual(profile.llm["timeout"], 300)


if __name__ == "__main__":
    unittest.main()
