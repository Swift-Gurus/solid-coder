"""Makes shared repository test fixtures importable across test groups."""

import sys
from pathlib import Path

import pytest

TEST_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(TEST_ROOT.parent))
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "testSupport/harness"))
for directory in (
    TEST_ROOT.parent / "testSupport/harness/fixtures",
    TEST_ROOT.parent / "testSupport/mcp-server",
    TEST_ROOT.parent / "testSupport/integration-tests/mcp",
    TEST_ROOT.parent / "testSupport/mcp-server/rules/dry",
    TEST_ROOT.parent / "testSupport/mcp-server/scoring/configuration",
    TEST_ROOT.parent / "testSupport/mcp-server/scoring",
    TEST_ROOT.parent / "testSupport/mcp-server/findings/submission",
    TEST_ROOT / "mcp-server",
    TEST_ROOT / "mcp-server/hooks",
    TEST_ROOT.parent / "mcp-server",
):
    sys.path.insert(0, str(directory))

# isort: split
# Initialize existing runtime compatibility paths before importing the live plugin.
import _path_bootstrap  # noqa: F401

pytest_plugins = [
    "testSupport.harness.live_selection.pytest_plugin",
    "testSupport.harness.session.command_fixture",
]


@pytest.fixture
def isolated_configuration_home(tmp_path, monkeypatch):
    home = tmp_path / "isolated-home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("SOLID_CODER_TEST_MODEL_PROFILE", raising=False)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    return home
