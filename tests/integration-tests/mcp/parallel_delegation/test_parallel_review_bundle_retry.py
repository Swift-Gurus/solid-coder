"""Verifies retry isolation for invalid delegated review artifacts."""

import pytest
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestParallelReviewBundleRetry
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies an invalid delegated rule result retries only its assignment.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestParallelReviewBundleRetry:
    @pytest.mark.parametrize("damage", ["missing", "corrupt", "directory"])
    def test_bad_terminal_rule_report_retries_only_its_assignment(
        self, bundled_review_case, damage
    ):
        case = bundled_review_case()

        report, audit = case.run_parallel(damage=damage)

        assert [entry["workflow_id"] for entry in report["rule_results"]] == [
            "frontmatter",
            "srp",
            "srp",
        ]
        assert [
            event["flow"] for event in audit if event["event"] == "delegation_failed"
        ] == ["frontmatter"]
        assert [
            event["flow"]
            for event in audit
            if event["event"] == "delegation_admitted" and event["attempt"] == 2
        ] == ["frontmatter"]
        assert (
            len(
                {
                    event["assignment_id"]
                    for event in audit
                    if event["event"] == "delegation_accepted"
                }
            )
            == 3
        )
