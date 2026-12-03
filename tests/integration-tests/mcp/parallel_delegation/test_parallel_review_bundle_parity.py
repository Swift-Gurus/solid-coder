"""Compares substantive bundled reports, provenance, and prepared-source behavior."""

from pathlib import Path

import pytest
from parallel_delegation.bundled_review_parity_case import BundledReviewParityCase

_ROOT = Path(__file__).resolve().parents[4]

"""
solid-name: TestParallelReviewBundleParity
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies bundled parallel review preserves canonical inline observations, scores, provenance, and scenario eligibility.
"""


class TestParallelReviewBundleParity:
    @pytest.fixture(autouse=True)
    def isolate(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)

    @pytest.mark.parametrize(
        ("empty", "rules"),
        [(False, ["frontmatter", "srp", "srp"]), (True, ["frontmatter"])],
    )
    def test_parallel_reports_match_inline_after_reverse_child_completion(
        self, tmp_path, empty, rules
    ):
        case = BundledReviewParityCase(tmp_path / "project", _ROOT, empty=empty)

        inline, _ = case.run_inline()
        parallel, audit = case.run_parallel()

        assert [rule["workflow_id"] for rule in parallel["rule_results"]] == [
            rule["workflow_id"] for rule in inline["rule_results"]
        ]
        assert parallel["rule_results"] == inline["rule_results"]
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

    @pytest.mark.parametrize("damage", ["missing", "corrupt", "directory"])
    def test_bad_terminal_rule_report_retries_only_its_assignment(
        self, tmp_path, damage
    ):
        case = BundledReviewParityCase(tmp_path / "project", _ROOT)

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
