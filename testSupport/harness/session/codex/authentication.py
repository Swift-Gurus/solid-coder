"""Links existing client authentication into an isolated runtime."""

from pathlib import Path

"""
solid-name: CodexSessionAuthentication
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Links client authentication into an isolated integration-session home.
"""


class CodexSessionAuthentication:
    def __init__(self, auth_path: Path) -> None:
        self._auth_path = auth_path

    def link(self, codex_home: Path) -> None:
        auth_path = self._auth_path
        if not auth_path.exists():
            raise RuntimeError(f"Codex auth file not found: {auth_path}")
        (codex_home / "auth.json").symlink_to(auth_path)
