"""Provisions the checkout plugin inside the isolated session."""

from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess

from testSupport.harness.session.codex.plugin_install_result import (
    CodexPluginInstallResult,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexPluginProvisioner
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Installs the checkout plugin and trusts only its verified isolated configuration.
"""


class CodexPluginProvisioner:
    def __init__(
        self,
        process: Callable[..., CompletedProcess[str]],
        decode_install: Callable[[str], CodexPluginInstallResult],
    ) -> None:
        self._process = process
        self._decode_install = decode_install

    def install(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        artifact_directory: Path,
    ) -> None:
        process = self._process(
            ["codex", "plugin", "add", "solid-coder@solid-coder", "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(request.project_root),
            env=environment,
        )
        (artifact_directory / "plugin-install.json").write_text(
            process.stdout,
            encoding="utf-8",
        )
        (artifact_directory / "plugin-install.stderr.log").write_text(
            process.stderr,
            encoding="utf-8",
        )
        if process.returncode != 0:
            raise RuntimeError(f"Codex plugin installation failed: {process.stderr}")

        source_config = request.plugin_root / ".config/mise/config.toml"
        if not source_config.is_file():
            return
        installed_root = self._decode_install(process.stdout).installed_path.resolve()
        cache_root = (Path(environment["CODEX_HOME"]) / "plugins/cache").resolve()
        if installed_root == cache_root or not installed_root.is_relative_to(
            cache_root
        ):
            raise RuntimeError("Installed plugin is outside the isolated plugin cache")
        copied_config = (installed_root / ".config/mise/config.toml").resolve()
        if not copied_config.is_relative_to(installed_root):
            raise RuntimeError("Copied mise config is outside the installed plugin")
        if (
            not copied_config.is_file()
            or copied_config.read_bytes() != source_config.read_bytes()
        ):
            raise RuntimeError("Copied mise config does not match the checkout")
        trust = self._process(
            ["mise", "trust", str(copied_config)],
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(request.project_root),
            env=environment,
        )
        (artifact_directory / "mise-trust.stdout.log").write_text(
            trust.stdout,
            encoding="utf-8",
        )
        (artifact_directory / "mise-trust.stderr.log").write_text(
            trust.stderr,
            encoding="utf-8",
        )
        if trust.returncode != 0:
            raise RuntimeError(
                f"Copied plugin mise trust failed: {trust.stderr or trust.stdout}"
            )
