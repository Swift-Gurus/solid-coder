"""Verifies skill, reference and agent markdown launches plugin scripts through the managed launcher."""

from importlib import import_module
from pathlib import Path

MarkdownLaunchScanner = import_module(
    "testSupport.mcp-server.runtime.markdown_launch_scanner"
).MarkdownLaunchScanner

PROJECT_ROOT = Path(__file__).resolve().parents[3]
LAUNCHER = PROJECT_ROOT / "mcp-server" / "runtime" / "run-python.sh"


"""
solid-name: TestMarkdownScriptLaunches
solid-category: unit-test
solid-description: Prevents skill, reference and agent markdown from launching plugin scripts with a bare python and checks routed script paths exist.
"""


class TestMarkdownScriptLaunches:
    def _scanner(self) -> MarkdownLaunchScanner:
        return MarkdownLaunchScanner(PROJECT_ROOT, ("skills", "references", "agents"))

    def test_no_markdown_launches_a_plugin_script_with_a_bare_python(self) -> None:
        assert self._scanner().bare_python_launches() == []

    def test_markdown_routes_plugin_scripts_through_the_launcher(self) -> None:
        routed = self._scanner().launcher_routed_paths()

        assert len(routed) >= 20
        for location, launcher, _ in routed:
            assert launcher is not None and launcher.resolve() == LAUNCHER, location

    def test_every_routed_script_exists(self) -> None:
        for location, _, script in self._scanner().launcher_routed_paths():
            assert script is None or script.is_file(), (location, script)
