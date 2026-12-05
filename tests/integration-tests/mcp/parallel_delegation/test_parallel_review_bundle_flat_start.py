"""Verifies initial model instructions for a bundled delegated rule."""

import pytest
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestParallelReviewBundleFlatStart
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies the initial flat response contains the prepared source and all ready SRP classifications.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestParallelReviewBundleFlatStart:
    def test_linked_flat_start_includes_prospective_source_once(
        self, bundled_review_case
    ):
        case = bundled_review_case()
        project = case.target.parent
        parent = case.start_parallel()
        offer = next(
            offer
            for offer in parent["delegations"]
            if offer["arguments"]["flow"] == "srp"
        )
        config = project / ".solid-coder/config.toml"
        config.write_text(
            config.read_text().replace(
                "[feature_flags]\n",
                '[feature_flags]\nflow_submission_format = "flat_array"\n',
            )
        )
        child = LinkedFlowProcess(project, "worker")

        started = child.call("flow_start", offer["arguments"])

        instructions = started["instructions"]
        assert "Prepared source for Twin" in instructions
        assert instructions.count("func prospectOnly() {}") == 1
        assert all(
            heading in instructions
            for heading in ("Verb Count", "Cohesion Groups", "Stakeholder Count")
        )
        assert "a1" in instructions and '"submissions"' in instructions
        assert set(started) == {"run_id", "status", "instructions"}
