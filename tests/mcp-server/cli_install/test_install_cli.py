"""Contract tests for the install_cli script (install and refresh subcommands)."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from install_cli_fixture import PLUGIN_ROOT, InstallCliFixture


class TestInstallCli(unittest.TestCase):
    def setUp(self):
        self.fixture = InstallCliFixture()
        self.addCleanup(self.fixture.close)

    def test_install_creates_executable_shim_with_plugin_root(self):
        result = self.fixture.run("install")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.fixture.shim.read_text()
        self.assertIn(f"# solid-coder-plugin-root: {PLUGIN_ROOT}", text)
        self.assertIn("mcp-server/build/apple/apple_build_cli.py", text)
        self.assertTrue(os.access(self.fixture.shim, os.X_OK))
        self.assertEqual(self.fixture.shim.stat().st_mode & 0o777, 0o755)
        self.assertIn(str(self.fixture.shim), result.stdout)

    def test_install_twice_succeeds(self):
        self.fixture.run("install")
        result = self.fixture.run("install")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_install_refuses_foreign_file(self):
        self.fixture.with_foreign_file()
        before = self.fixture.shim.read_text()
        result = self.fixture.run("install")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Refusing", result.stdout)
        self.assertEqual(self.fixture.shim.read_text(), before)

    def test_install_warns_when_bin_dir_not_on_path(self):
        result = self.fixture.run("install", bin_on_path=False)
        self.assertIn("not on your PATH", result.stdout)

    def test_install_is_quiet_about_path_when_bin_dir_on_path(self):
        result = self.fixture.run("install", bin_on_path=True)
        self.assertNotIn("PATH", result.stdout)

    def test_refresh_without_shim_creates_nothing(self):
        result = self.fixture.run("refresh")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertFalse(self.fixture.shim.exists())

    def test_refresh_rewrites_shim_for_other_root(self):
        self.fixture.with_shim_for_root("/old/plugin/root")
        result = self.fixture.run("refresh")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn(
            f"# solid-coder-plugin-root: {PLUGIN_ROOT}", self.fixture.shim.read_text()
        )

    def test_refresh_leaves_current_shim_untouched(self):
        self.fixture.run("install")
        before = self.fixture.shim.stat().st_mtime_ns
        result = self.fixture.run("refresh")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.fixture.shim.stat().st_mtime_ns, before)

    def test_refresh_leaves_foreign_file_untouched(self):
        self.fixture.with_foreign_file()
        before = self.fixture.shim.read_text()
        result = self.fixture.run("refresh")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.fixture.shim.read_text(), before)

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory permissions")
    def test_refresh_swallows_write_errors_to_stderr(self):
        self.fixture.with_shim_for_root("/old/plugin/root")
        self.fixture.bin_dir.chmod(0o555)
        self.addCleanup(self.fixture.bin_dir.chmod, 0o755)
        result = self.fixture.run("refresh")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("refresh failed", result.stderr)

    def test_installed_shim_runs_apple_build_detect(self):
        self.fixture.run("install")
        project = self.fixture.root / "project"
        project.mkdir()
        result = self.fixture.run_shim("detect", "--project-path", str(project))
        if "failed to install runtime" in result.stderr or (
            "needs uv or python3.12" in result.stderr
        ):
            self.skipTest("plugin runtime cannot be provisioned on this machine")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("system: unknown", result.stdout)


if __name__ == "__main__":
    unittest.main()
