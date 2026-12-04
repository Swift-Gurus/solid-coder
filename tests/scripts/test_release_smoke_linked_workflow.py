"""Verifies the release package loads and links bundled workflows."""

import sys
from pathlib import Path

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmokeLinkedWorkflow
solid-category: unit-test
solid-description: Verifies that the copied release package loads and links workflows without development assets.
"""


class TestReleaseSmokeLinkedWorkflow:
    def test_copied_parallel_bundle_supports_a_linked_workflow(
        self, tmp_path: Path
    ) -> None:
        package = tmp_path / "installed plugin"
        project = tmp_path / "unrelated project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        root = Path(__file__).resolve().parents[2]
        SMOKE.copy_package(root, package)
        host_bin = Path(sys._base_executable).parent
        environment = SMOKE.clean_environment(home, host_bin, package, project)
        environment["SOLID_CODER_RUNTIME_HOME"] = str(
            root / ".solid-coder/.artifacts/test/plugin-runtime"
        )

        SMOKE.check_linked_workflow_bundle(package, project, environment)
