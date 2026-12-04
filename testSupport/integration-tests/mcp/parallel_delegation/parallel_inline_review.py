"""Drives inline review to capture its canonical results."""

from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.review_script import DelegationReviewScript

"""
solid-name: ParallelInlineReview
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Captures ordered review results by driving an inline workflow to completion.
"""


class ParallelInlineReview:
    def __init__(self, script: DelegationReviewScript) -> None:
        self.script = script

    def collect(self, project: DelegationProjectFixture) -> list:
        endpoint = DelegationMcpEndpoint(project.root, "inline")
        started = self.script.preparation(endpoint)
        run_id = started["run_id"]
        current = endpoint.next(
            run_id, {started["steps"][0]["instance_id"]: project.prepared}
        )
        results = None
        for _ in range(12):
            assert current.get("error") is None, current
            if current["status"] == "done":
                break
            outputs = {}
            for step in current["steps"]:
                prompt = step["prompt"]
                if prompt.startswith("Published results"):
                    results = self.script.prompt_value(prompt, "Published results")
                outputs[step["instance_id"]] = self.script.submission(step)
            assert outputs, current
            current = endpoint.next(run_id, outputs)
        assert current["status"] == "done", current
        assert results is not None
        return results
