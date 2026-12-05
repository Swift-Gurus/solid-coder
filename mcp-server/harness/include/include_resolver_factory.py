"""Composes production workflow include resolution."""

from __future__ import annotations

from collections.abc import Callable

from harness.collection.collection_source_reference_parser import (
    CollectionSourceReferenceParser,
)
from harness.condition.condition_conjoiner import ConditionConjoiner
from harness.condition.condition_serializer_factory import make_condition_serializer
from harness.condition.step_condition_qualifier import StepConditionQualifying
from harness.delegation.delegation_ancestry import DelegationAncestry
from harness.delegation.worker_mode import WorkerMode
from harness.expression.inline_group_source_resolver import InlineGroupSourceResolver
from harness.flow.flow_validation_error_creating import FlowValidationErrorCreating
from harness.identity.local_nested_identity_qualifier import (
    LocalNestedIdentityQualifier,
)
from harness.include.dataclass_include_alias_group_replacer import (
    DataclassIncludeAliasGroupReplacer,
)
from harness.include.delegated_include_resolution_merger import (
    DelegatedIncludeResolutionMerger,
)
from harness.include.include_cycle_guard import IncludeCycleGuard
from harness.include.include_group_dynamic_checker import IncludeGroupDynamicChecker
from harness.include.include_resolution_merger import IncludeResolutionMerger
from harness.include.include_resolver import IncludeResolver
from harness.include.include_source_expansion_preparer import (
    IncludeSourceExpansionPreparer,
)
from harness.include.include_source_resolver import IncludeSourceResolver
from harness.include.include_step_appender import IncludeStepAppender
from harness.include.include_traverser import IncludeTraverser
from harness.include.nested_include_alias_group_qualifier import (
    NestedIncludeAliasGroupQualifier,
)
from harness.include.nested_include_child_group_policy_selector import (
    NestedIncludeChildGroupPolicySelector,
)
from harness.include.nested_include_child_group_transformer import (
    NestedIncludeChildGroupTransformer,
)
from harness.include.nested_include_qualifier import NestedIncludeQualifier
from harness.include.nested_include_resolution_merger import (
    NestedIncludeResolutionMerger,
)
from harness.include.path_include_entry_reader import PathIncludeEntryReader
from harness.include.path_include_source_resolver import PathIncludeSourceResolver
from harness.include.runtime_include_group_dynamic_checker import (
    RuntimeIncludeGroupDynamicChecker,
)
from harness.include.workflow_include_policy_resolver import (
    WorkflowIncludePolicyResolver,
)
from harness.include.workflow_include_runtime_parsing import (
    WorkflowIncludeRuntimeParsing,
)
from harness.include.workflow_include_source_resolver import (
    WorkflowIncludeSourceResolver,
)
from harness.metric.metric_scoring_source_qualifier import MetricScoringSourceQualifier
from harness.path.path_building import PathBuilding
from harness.path.path_canonicalizer import PathCanonicalizer
from harness.review.review_policy_loading import ReviewPolicyLoading
from harness.rule.catalog_rule_set_members_resolver import CatalogRuleSetMembersResolver
from harness.rule.combined_rule_presentation_factory import (
    CombinedRulePresentationFactory,
)
from harness.rule.enrolled_rule_sources_selector import EnrolledRuleSourcesSelector
from harness.rule.policy_rule_set_members_resolver import PolicyRuleSetMembersResolver
from harness.rule.rule_enablement_resolver import RuleEnablementResolver
from harness.rule.rule_match_condition_compiler import RuleMatchConditionCompiler
from harness.rule.rule_scope_runtime_adapter_resolver_factory import (
    RuleScopeRuntimeAdapterResolverFactory,
)
from harness.rule.rule_selection_condition_compiler import (
    RuleSelectionConditionCompiler,
)
from harness.rule.rule_set_include_reference import RuleSetIncludeReference
from harness.rule.rule_set_include_reference_parser import RuleSetIncludeReferenceParser
from harness.rule.rule_set_include_source_resolver import RuleSetIncludeSourceResolver
from harness.rule.rule_set_member_resolver import RuleSetMemberResolver
from harness.rule.rule_set_member_serializer import RuleSetMemberSerializer
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.step.step_declaring_file_resolver import StepDeclaringFileResolver
from harness.step.step_output_reference_parser import StepOutputReferenceParser
from harness.step.step_qualifier import StepQualifier
from harness.step.step_source_annotating import StepSourceAnnotating
from harness.validation.ordered_string_collector import OrderedStringCollector
from harness.workflow.workflow_catalog_resolving import WorkflowCatalogResolving
from harness.workflow.workflow_config_resource_loading import (
    WorkflowConfigResourceLoading,
)
from harness.workflow.workflow_expression_parser import WorkflowExpressionParser
from harness.workflow.workflow_expression_serializer import WorkflowExpressionSerializer
from harness.workflow.workflow_output_declaration_parser import (
    WorkflowOutputDeclarationParser,
)
from harness.workflow.workflow_resource_reference_creating import (
    WorkflowResourceReferenceCreating,
)
from scoring.yaml_config_file_loader import ConfigFileLoading

"""
solid-name: IncludeResolverFactory
solid-category: factory
solid-spec: [SPEC-027, SPEC-035, SPEC-039]
solid-description: Provides production workflow include resolvers.
"""


class IncludeResolverFactory:
    def __init__(
        self,
        file_loader: ConfigFileLoading,
        resource_loader: WorkflowConfigResourceLoading,
        catalog_resolver: WorkflowCatalogResolving,
        source_annotator: StepSourceAnnotating,
        runtime_parser: WorkflowIncludeRuntimeParsing,
        path_builder: PathBuilding,
        subflow_reference_factory: WorkflowResourceReferenceCreating,
        output_parser: WorkflowOutputDeclarationParser,
        error_factory: FlowValidationErrorCreating,
        condition_qualifier: StepConditionQualifying,
        parallel_delegate: Callable[[], WorkerMode],
        review_policy_loader: ReviewPolicyLoading | None = None,
        ancestry: DelegationAncestry | None = None,
    ) -> None:
        self._file_loader = file_loader
        self._resource_loader = resource_loader
        self._catalog_resolver = catalog_resolver
        self._source_annotator = source_annotator
        self._runtime_parser = runtime_parser
        self._path_builder = path_builder
        self._subflow_reference_factory = subflow_reference_factory
        self._output_parser = output_parser
        self._error_factory = error_factory
        self._condition_qualifier = condition_qualifier
        self._review_policy_loader = review_policy_loader
        self._parallel_delegate = parallel_delegate
        self._ancestry = ancestry

    def make(self) -> IncludeResolver:
        condition_conjoiner = ConditionConjoiner()
        catalog_rule_members = CatalogRuleSetMembersResolver(
            source_selector=EnrolledRuleSourcesSelector(self._catalog_resolver),
            member_resolver=RuleSetMemberResolver(
                match_compiler=RuleMatchConditionCompiler(
                    RuleSelectionConditionCompiler(),
                    condition_conjoiner,
                ),
                condition_conjoiner=condition_conjoiner,
                runtime_adapters=RuleScopeRuntimeAdapterResolverFactory().make(),
            ),
        )
        rule_members = (
            catalog_rule_members
            if self._review_policy_loader is None
            else PolicyRuleSetMembersResolver(
                members=catalog_rule_members,
                policy_loader=self._review_policy_loader,
                enablement=RuleEnablementResolver(),
            )
        )
        resolution_merger = IncludeResolutionMerger(
            step_appender=IncludeStepAppender(),
            nested_merger=NestedIncludeResolutionMerger(
                ordered_strings=OrderedStringCollector(),
                dynamic_group_checker=RuntimeIncludeGroupDynamicChecker(
                    IncludeGroupDynamicChecker()
                ),
                child_group_transformer=NestedIncludeChildGroupTransformer(
                    policy_selector=NestedIncludeChildGroupPolicySelector(),
                    presentation_factory=CombinedRulePresentationFactory(),
                    group_replacer=DataclassIncludeAliasGroupReplacer(),
                ),
            ),
        )
        return IncludeResolver(
            path_canonicalizer=PathCanonicalizer(self._path_builder),
            ancestry=self._ancestry,
            traverser=IncludeTraverser(
                source_resolver=IncludeSourceResolver(
                    resolvers=[
                        RuleSetIncludeSourceResolver(
                            reference_parser=RuleSetIncludeReferenceParser(
                                PydanticModelDecoder(
                                    model_type=RuleSetIncludeReference,
                                )
                            ),
                            runtime_parser=self._runtime_parser,
                            members_resolver=rule_members,
                            member_serializer=RuleSetMemberSerializer(
                                make_condition_serializer()
                            ),
                        ),
                        WorkflowIncludeSourceResolver(
                            file_loader=self._file_loader,
                            catalog_resolver=self._catalog_resolver,
                            source_annotator=self._source_annotator,
                            runtime_parser=self._runtime_parser,
                            output_parser=self._output_parser,
                            error_factory=self._error_factory,
                        ),
                        PathIncludeSourceResolver(
                            entry_reader=PathIncludeEntryReader(self._error_factory),
                            declaring_file_resolver=StepDeclaringFileResolver(
                                self._path_builder
                            ),
                            resource_loader=self._resource_loader,
                            reference_factory=self._subflow_reference_factory,
                            source_annotator=self._source_annotator,
                            runtime_parser=self._runtime_parser,
                            output_parser=self._output_parser,
                            error_factory=self._error_factory,
                        ),
                        InlineGroupSourceResolver(
                            self._source_annotator,
                            self._runtime_parser,
                            self._error_factory,
                        ),
                    ],
                    error_factory=self._error_factory,
                ),
                expansion_preparer=IncludeSourceExpansionPreparer(
                    IncludeCycleGuard(self._error_factory),
                    WorkflowIncludePolicyResolver(self._parallel_delegate),
                ),
                nested_qualifier=NestedIncludeQualifier(
                    step_qualifier=StepQualifier(
                        metric_source_qualifier=MetricScoringSourceQualifier(
                            expression_parser=WorkflowExpressionParser(),
                            reference_parser=CollectionSourceReferenceParser(
                                step_reference_parser=StepOutputReferenceParser(),
                            ),
                            expression_serializer=WorkflowExpressionSerializer(),
                        ),
                        condition_qualifier=self._condition_qualifier,
                    ),
                    group_qualifier=NestedIncludeAliasGroupQualifier(
                        identity=LocalNestedIdentityQualifier()
                    ),
                ),
                resolution_merger=DelegatedIncludeResolutionMerger(resolution_merger),
            ),
        )
