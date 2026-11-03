"""Preserves runtime diagnostics while excluding authentication."""

import shutil
from pathlib import Path

"""
solid-name: CodexRuntimeArtifactPreserver
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Preserves isolated integration-session diagnostics without retaining authentication files.
"""


class CodexRuntimeArtifactPreserver:
    def preserve(
        self,
        codex_home: Path,
        artifact_directory: Path,
    ) -> None:
        runtime_artifacts = artifact_directory / "codex-runtime"
        runtime_artifacts.mkdir(parents=True, exist_ok=True)
        for directory_name in ("sessions", "log"):
            directory = codex_home / directory_name
            if directory.exists():
                shutil.copytree(directory, runtime_artifacts / directory_name)
        for pattern in ("config.toml", "state_*.sqlite*", "logs_*.sqlite*"):
            for source in codex_home.glob(pattern):
                shutil.copy2(source, runtime_artifacts / source.name)
