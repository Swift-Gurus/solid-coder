"""Compares inline and parallel bundled results for the same prepared source."""

import pytest
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestParallelReviewBundleParity
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies bundled parallel review preserves canonical inline results and their source provenance.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestParallelReviewBundleParity:
    @pytest.mark.parametrize(
        ("empty", "rules"),
        [(False, ["frontmatter", "srp", "srp"]), (True, ["frontmatter"])],
    )
    def test_parallel_reports_match_inline_after_reverse_child_completion(
        self, bundled_review_case, empty, rules
    ):
        case = bundled_review_case(empty=empty)

        inline, _ = case.run_inline()
        parallel, audit = case.run_parallel()

        assert [rule["workflow_id"] for rule in parallel["rule_results"]] == [
            rule["workflow_id"] for rule in inline["rule_results"]
        ]
        assert parallel["rule_results"] == [
            {
                **rule,
                "rule_instance_id": f"parallel_rule_reviews.{rule['rule_instance_id']}",
                "provenance": {
                    **rule["provenance"],
                    "scope_identity": f"parallel_rule_reviews.{rule['provenance']['scope_identity']}",
                },
            }
            for rule in inline["rule_results"]
        ]
        assert parallel["severity"] == inline["severity"]
        assert not case.target.exists()
        assert (
            sum(
                event["event"] == "step_completed"
                and event["step_id"] == "prepare_review"
                for event in audit
            )
            == 1
        )
        assert [rule["workflow_id"] for rule in parallel["rule_results"]] == rules
        if not empty:
            twin_starts = [
                started["run_id"]
                for started in case.delegated_starts
                if any(
                    "Prepared source for Twin" in step["prompt"]
                    and "func prospectOnly() {}" in step["prompt"]
                    for step in started["steps"]
                )
            ]
            assert len(set(twin_starts)) == 2
