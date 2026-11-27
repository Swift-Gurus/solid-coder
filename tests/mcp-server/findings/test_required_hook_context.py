"""Exercises health-session context rejection at the real pipeline boundary."""

import json

from submission_context_fixture import SubmissionContextFixture
from submission_fixtures import make_schema_srp_partial

"""
solid-name: TestRequiredHookContext
solid-category: unit-test
solid-description: Verifies health submissions require their own valid context before persistence while standalone submissions remain supported.
"""


class TestRequiredHookContext(SubmissionContextFixture):
    def test_wrong_directory_is_rejected_without_creating_output_then_correct_retry_succeeds(
        self,
    ):
        expected = self.root / "health-60ea8282-babe-4eb5-828a-75d22afde6c7"
        wrong = self.root / "health-60ea8282-babe-4eb5-828a-75f3-82c1-96406839d970"
        self.write_context(expected)
        submit = self.submitter()
        response = submit(str(wrong), {"SRP": make_schema_srp_partial()})
        self.assertEqual(response.get("error"), "invalid_hook_context")
        self.assertEqual(response["output_dir"], str(wrong))
        self.assertIn("output_dir", response["message"])
        self.assertFalse(wrong.exists())
        self.assertFalse((expected / "SRP/review-output.json").exists())
        accepted = submit(str(expected), {"SRP": make_schema_srp_partial()})
        self.assertNotIn("error", accepted)
        output = json.loads((expected / "SRP/review-output.json").read_text())
        self.assertEqual(output["files"][0]["file_path"], "/src/Expected.swift")

    def test_malformed_context_is_rejected_before_persistence(self):
        directory = self.root / "health-request"
        directory.mkdir()
        (directory / "hook-input.json").write_text("{broken", encoding="utf-8")
        response = self.submitter()(str(directory), {"SRP": make_schema_srp_partial()})
        self.assertEqual(response.get("error"), "invalid_hook_context")
        self.assertFalse((directory / "SRP").exists())

    def test_context_owned_by_another_directory_is_rejected_before_persistence(self):
        directory = self.root / "health-request"
        self.write_context(directory, self.root / "health-other")
        response = self.submitter()(str(directory), {"SRP": make_schema_srp_partial()})
        self.assertEqual(response.get("error"), "invalid_hook_context")
        self.assertFalse((directory / "SRP").exists())

    def test_standalone_submission_without_hook_context_remains_supported(self):
        directory = self.root / "standalone"
        response = self.submitter("normal")(
            str(directory), {"SRP": make_schema_srp_partial()}
        )
        self.assertNotIn("error", response)
        self.assertTrue((directory / "SRP/review-output.json").is_file())

    def test_each_valid_requested_directory_keeps_its_own_context(self):
        first = self.root / "health-first"
        second = self.root / "health-second"
        self.write_context(first)
        self.write_context(second)
        submit = self.submitter()
        for directory in (first, second):
            response = submit(str(directory), {"SRP": make_schema_srp_partial()})
            self.assertNotIn("error", response)
            self.assertTrue((directory / "SRP/review-output.json").is_file())
