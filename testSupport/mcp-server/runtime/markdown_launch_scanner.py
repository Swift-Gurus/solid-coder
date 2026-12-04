"""
solid-name: MarkdownLaunchScanner
solid-category: unit-test
solid-description: Finds plugin script launches written in skill, reference and agent markdown.
"""

import re
from pathlib import Path

PLUGIN_MARKERS = (
    "${CLAUDE_PLUGIN_ROOT}",
    "{SKILL_ROOT}",
    "{PLUGIN_ROOT}",
    "{GATEWAY}",
    "mcp-server/",
    "skills/",
)
BARE_PYTHON = re.compile(r"(?<![\w./-])(?:python3(?:\.\d+)?|python)\s+(\S+)")
LAUNCHER = re.compile(r"(\S*)run-python\.sh\s+(\S+)")
TRIM = "`'\"),"


class MarkdownLaunchScanner:
    """Reads markdown under the plugin root and reports how it launches scripts."""

    def __init__(self, plugin_root: Path, directories: tuple[str, ...]) -> None:
        self._plugin_root = plugin_root
        self._directories = directories

    def _documents(self) -> list[Path]:
        return sorted(
            document
            for directory in self._directories
            for document in (self._plugin_root / directory).rglob("*.md")
        )

    def _lines(self) -> list[tuple[Path, int, str]]:
        return [
            (document, number, line)
            for document in self._documents()
            for number, line in enumerate(
                document.read_text(encoding="utf-8").splitlines(), start=1
            )
        ]

    def _is_plugin_script(self, token: str) -> bool:
        return token.endswith((".py", "{GATEWAY}")) and any(
            marker in token for marker in PLUGIN_MARKERS
        )

    def _location(self, document: Path, number: int) -> str:
        return f"{document.relative_to(self._plugin_root)}:{number}"

    def bare_python_launches(self) -> list[str]:
        return [
            f"{self._location(document, number)}: {line.strip()}"
            for document, number, line in self._lines()
            for match in BARE_PYTHON.finditer(line)
            if self._is_plugin_script(match.group(1).strip(TRIM))
        ]

    def _resolve(self, document: Path, token: str) -> Path | None:
        token = token.strip(TRIM)
        for placeholder in ("${CLAUDE_PLUGIN_ROOT}/", "{PLUGIN_ROOT}/"):
            if token.startswith(placeholder):
                return self._plugin_root / token[len(placeholder) :]
        if token.startswith("{SKILL_ROOT}/"):
            skill_root = self._plugin_root.joinpath(
                *document.relative_to(self._plugin_root).parts[:2]
            )
            return skill_root / token[len("{SKILL_ROOT}/") :]
        if token.startswith(("{", "/", "$")):
            return None
        return self._plugin_root / token

    def launcher_routed_paths(self) -> list[tuple[str, Path | None, Path | None]]:
        """Returns location, resolved launcher and resolved script for each routed launch."""
        return [
            (
                self._location(document, number),
                self._resolve(document, match.group(1) + "run-python.sh"),
                self._resolve(document, match.group(2)),
            )
            for document, number, line in self._lines()
            for match in LAUNCHER.finditer(line)
        ]
