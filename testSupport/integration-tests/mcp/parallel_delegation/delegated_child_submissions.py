"""Drives delegated model steps with deterministic outputs."""

from collections.abc import Callable

"""
solid-name: DelegatedChildSubmissions
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Submits expected results for delegated workflow test cases.
"""


class DelegatedChildSubmissions:
    def __init__(self, call: Callable[[str, dict], dict], outputs: dict) -> None:
        self._call = call
        self._expected = outputs

    def submit(self, offer: dict) -> tuple[dict, int]:
        result = self._call("flow_start", offer)
        run_id = result["run_id"]
        submissions = 0
        while result["steps"] and submissions < len(self._expected):
            outputs = self._outputs(result["steps"])
            result = self._call("flow_next", {"run_id": run_id, "outputs": outputs})
            assert result.get("error") is None, result
            submissions += 1
        return result, submissions

    def _outputs(self, steps: list[dict]) -> dict:
        batch = steps[0]["batch"]
        if batch is not None and "workflow_alias" in batch:
            return {batch["label"]: {batch["workflow_alias"]: self._expected}}
        return {
            step["instance_id"]: self._expected[step["step_id"].rsplit(".", 1)[-1]]
            for step in steps
        }
