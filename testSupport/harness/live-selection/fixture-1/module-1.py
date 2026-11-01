"""Inert legacy contract definitions for testing explicit live-case selection."""

import json
import tomllib
import unittest
from pathlib import Path

import pytest

from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader

pytestmark = [pytest.mark.live, pytest.mark.live_gate]
ROOT = Path.cwd()
(ROOT / "live-imported").touch()


class TomlReader:
    def load_toml(self, path):
        return tomllib.loads(path.read_text())


class GateContract(unittest.TestCase):
    __test__ = False
    WORKFLOW_ID = "probe"
    FIXTURE = ROOT / "fixture-1.swift"

    def test_selected_profile(self):
        profile = ModelProfileLoader(ROOT, TomlReader()).load(self.MODEL_PROFILE)
        (ROOT / "selected-profile.json").write_text(json.dumps(profile.llm))


class TestFirstBackend(GateContract):
    __test__ = True
    MODEL_PROFILE = "codex"


class TestSecondBackend(GateContract):
    __test__ = True
    MODEL_PROFILE = "claude"
