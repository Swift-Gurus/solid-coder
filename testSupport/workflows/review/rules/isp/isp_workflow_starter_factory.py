"""Creates starters for the ISP rule from an analyzed protocol fixture."""

from harness.rule.rule_applicability_context import RuleApplicabilityContext
from review.normalized_review_unit import NormalizedReviewUnit
from source.file_analysis_source import FileAnalysisSource
from source.prepare_search_targets_input import PrepareSearchTargetsInput
from source.prepare_search_targets_operation_factory import (
    PrepareSearchTargetsOperationFactory,
)
from source.search_target_granularity import SearchTargetGranularity
from source.source_search_context import SourceSearchContext

from testSupport.harness.workflow.parameters.isp_rule_workflow_parameters import (
    ISPRuleWorkflowParameters,
)
from testSupport.workflows.review.validation.parameters_rule_workflow_starter import (
    ParametersRuleWorkflowStarter,
)
from testSupport.workflows.review.validation.prepared_rule_review_unit import (
    PreparedRuleReviewUnit,
)
from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_starter_making import (
    RuleWorkflowStarterMaking,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: IspWorkflowStarterFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow starters that review the protocol found in the canonical interface-segregation fixture with prepared source context.
"""


class IspWorkflowStarterFactory(RuleWorkflowStarterMaking):
    def make(self, context: RuleValidationContext) -> RuleWorkflowStarting:
        fixture = context.project_root / "Fixture.swift"
        fixture.write_text(
            context.scenario.fixture_path.read_text(encoding="utf-8"), encoding="utf-8"
        )
        prepared = (
            PrepareSearchTargetsOperationFactory()
            .make(context.project_directory)
            .execute(
                PrepareSearchTargetsInput(
                    source=FileAnalysisSource(path=fixture),
                    granularity=SearchTargetGranularity.UNIT,
                ),
            )
        )
        protocol = next(
            target for target in prepared.targets if target.kind == "protocol"
        )
        parameters = ISPRuleWorkflowParameters(
            review_unit=NormalizedReviewUnit(
                target=protocol,
                applicability=RuleApplicabilityContext(
                    file_extension=".swift", unit_kind="protocol", tags=[]
                ),
                tag_evidence=[],
            ),
            source_context=SourceSearchContext(sources=[prepared.snapshot]),
        )
        return ParametersRuleWorkflowStarter(
            context.orchestrator,
            context.scenario.workflow_id,
            PreparedRuleReviewUnit(
                RuleReviewUnitFixture(protocol.name, f"protocol {protocol.name} {{"),
                parameters.model_dump(mode="json"),
            ),
        )
