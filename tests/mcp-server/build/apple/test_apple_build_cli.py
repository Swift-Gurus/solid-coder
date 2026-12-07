"""Contract tests for the apple-build command line (exit codes and output)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from apple_build_cli_fixture import AppleBuildCliFixture


class TestAppleBuildCli(unittest.TestCase):
    def setUp(self):
        self.fixture = AppleBuildCliFixture()
        self.addCleanup(self.fixture.close)

    def test_detect_prints_system_and_exits_zero(self):
        self.fixture.with_package_swift()
        result = self.fixture.run("detect")
        self.assertEqual(result.returncode, 0)
        self.assertIn("system: swift", result.stdout)

    def test_test_on_swift_package_is_unsupported(self):
        self.fixture.with_package_swift()
        result = self.fixture.run("test")
        self.assertEqual(result.returncode, 3)
        self.assertIn("unsupported", result.stdout)

    def test_test_on_empty_directory_is_unsupported(self):
        result = self.fixture.run("test")
        self.assertEqual(result.returncode, 3)

    def test_test_on_xcodeproj_without_target_is_usage_error(self):
        self.fixture.with_xcodeproj()
        result = self.fixture.run("test")
        self.assertEqual(result.returncode, 2)
        self.assertIn("SWIFT_TEST_SCHEME", result.stdout)

    def test_test_on_tuist_without_target_omits_scheme(self):
        self.fixture.with_tuist()
        result = self.fixture.run("test")
        self.assertEqual(result.returncode, 0, result.stdout)
        test_call = [c for c in self.fixture.tuist_calls() if c.startswith("test")]
        self.assertEqual(len(test_call), 1)
        self.assertTrue(test_call[0].startswith("test --result-bundle-path"))

    def test_test_on_tuist_with_target_passes_scheme(self):
        self.fixture.with_tuist()
        result = self.fixture.run("test", "--target", "MyApp")
        self.assertEqual(result.returncode, 0, result.stdout)
        test_call = [c for c in self.fixture.tuist_calls() if c.startswith("test")]
        self.assertTrue(test_call[0].startswith("test MyApp --result-bundle-path"))

    def test_failing_tuist_test_exits_one(self):
        self.fixture.with_tuist()
        result = self.fixture.run("test", tuist_test_exit=1)
        self.assertEqual(result.returncode, 1)

    def test_build_with_unknown_system_exits_three(self):
        result = self.fixture.run("build", "--target", "MyApp")
        self.assertEqual(result.returncode, 3)
        self.assertIn("no build system found", result.stdout)

    def test_missing_subcommand_is_usage_error(self):
        result = self.fixture.run()
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
