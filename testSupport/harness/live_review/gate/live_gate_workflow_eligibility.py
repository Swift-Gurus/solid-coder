from collections.abc import Hashable
from collections.abc import Set as AbstractSet
from pathlib import Path

import yaml
from harness.review.review_result import ReviewResult
from harness.rule.rule_applicability_evaluator import RuleApplicabilityEvaluator
from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_scope import RuleScope
from review.normalized_review_input import NormalizedReviewInput

from testSupport.harness.live_review.assertions.expectation import FULL_HEALTH_RULES

RuleCoverage = tuple[AbstractSet[Hashable], AbstractSet[Hashable]]

"""
solid-name: LiveGateWorkflowEligibility
solid-category: test-support
solid-description: Projects coverage keys from persisted gate reviews and canonical rule applicability.
"""


class LiveGateWorkflowEligibility:
    def __init__(self, applicability: RuleApplicabilityEvaluator) -> None:
        self._applicability = applicability

    def project(
        self, project_root: Path | None, document: dict, result: ReviewResult
    ) -> RuleCoverage:
        workflow_ids = (document["workflow"] or {}).get("workflow_ids")
        prepared = [
            step
            for step in document["events"]
            if (step["local_step_id"] or step["step_id"]) == "prepare_review"
        ]
        if (
            workflow_ids is None
            and not prepared
            and result.workflow_id == "solid-gate-on-write"
        ):
            return {rule.workflow_id for rule in result.rule_results}, set(
                FULL_HEALTH_RULES
            )
        if workflow_ids is None or len(prepared) != 1 or project_root is None:
            raise AssertionError("Incomplete persisted workflow eligibility evidence")
        normalized = NormalizedReviewInput.model_validate(prepared[0]["outputs"])
        observed = {
            (rule.workflow_id, rule.provenance.source_index)
            for rule in result.rule_results
        }
        return observed, self._eligible_rule_units(
            project_root, set(workflow_ids), normalized
        )

    def _eligible_rule_units(
        self,
        project_root: Path,
        included_workflows: set[str],
        normalized: NormalizedReviewInput,
    ) -> set[tuple[str, int]]:
        rules = project_root / "workflows/review/rules"
        declared = {
            path.parent.name: path
            for path in rules.glob("*/workflow.yaml")
            if path.parent.name in included_workflows
        }
        missing = set(FULL_HEALTH_RULES) - declared.keys()
        if missing:
            raise AssertionError(f"Missing declared gate rules: {sorted(missing)}")
        required = set()
        for rule_id, path in declared.items():
            rule = RuleDeclaration.model_validate(
                yaml.safe_load(path.read_text())["rule"]
            )
            inputs = (
                [normalized.review_file]
                if rule.scope is RuleScope.FILE
                else normalized.units
            )
            required.update(
                (rule_id, index)
                for index, source in enumerate(inputs)
                if self._applicability.evaluate(rule, source.applicability).applicable
            )
        return required
