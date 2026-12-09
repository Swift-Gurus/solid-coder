"""Writes a workflow that includes one bundled rule in an aggregate batch."""

from pathlib import Path

"""
solid-name: AggregateRuleWorkflowWriter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Writes a wrapper workflow that identifies review targets and includes one bundled review rule per target in a combined aggregate batch.
"""


class AggregateRuleWorkflowWriter:
    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def write(self, rule_workflow_id: str) -> Path:
        workflow = self._directory / "workflow.yaml"
        workflow.write_text(
            f"id: {rule_workflow_id}-aggregate-test\n"
            f"name: {rule_workflow_id} aggregate test\n"
            "max_turns: 10\n"
            "steps:\n"
            "  - id: targets\n"
            "    prompt: Identify the test target.\n"
            "    outputs:\n"
            "      - name: units\n"
            "        type: data\n"
            "        schema: {type: array, items: {type: object}}\n"
            "  - group: aggregate_reviews\n"
            "    execution: {mode: aggregate}\n"
            "    presentation: {mode: combined}\n"
            "    steps:\n"
            f"      - include: {{workflow: {rule_workflow_id}}}\n"
            "        as: review\n"
            "        depends_on: [targets]\n"
            "        for_each:\n"
            "          source: '{{steps.targets.outputs.units}}'\n"
            "          mode: batch\n"
            "          label: '{{item.target.name}}'\n"
            "        with:\n"
            "          review_unit: '{{item}}'\n",
            encoding="utf-8",
        )
        return workflow
