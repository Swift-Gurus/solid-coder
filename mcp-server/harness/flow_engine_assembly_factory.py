"""Assembles a fully configured flow execution engine."""

from __future__ import annotations

from collections.abc import Callable

from findings.metric_additional_info import MetricAdditionalInfo
from gate.gate_logger import GateLogger
from harness.collection.collection_metric_evaluator_factory import (
    CollectionMetricEvaluatorFactory,
)
from harness.collection.collection_metric_reducer_decoder_factory import (
    CollectionMetricReducerDecoderFactory,
)
from harness.collection.collection_metric_step_instance_builder import (
    CollectionMetricStepInstanceBuilder,
)
from harness.collection.collection_reference_validator_factory import (
    CollectionReferenceValidatorFactory,
)
from harness.collection.collection_source_reference_parser import (
    CollectionSourceReferenceParser,
)
from harness.collection.output_collection_resolver import OutputCollectionResolver
from harness.collection.step_collection_uses_resolver import StepCollectionUsesResolver
from harness.collection.strict_collection_value_matcher import (
    StrictCollectionValueMatcher,
)
from harness.command.command_allowlist_resolver import CommandAllowlistResolver
from harness.command.command_allowlist_resolving import CommandAllowlistResolving
from harness.command.command_allowlist_validator import CommandAllowlistValidator
from harness.condition.comparison_condition_parser import ComparisonConditionParser
from harness.condition.composition_condition_parser import CompositionConditionParser
from harness.condition.condition_comparator import ConditionComparator
from harness.condition.condition_declaration_evaluator import (
    ConditionDeclarationEvaluator,
)
from harness.condition.condition_evaluator import ConditionEvaluator
from harness.condition.condition_parser import ConditionParser
from harness.condition.condition_reference_resolver import ConditionReferenceResolver
from harness.condition.condition_serializer_factory import make_condition_serializer
from harness.condition.condition_value_matcher import ConditionValueMatcher
from harness.condition.step_condition_qualifier import StepConditionQualifier
from harness.delegation.delegation_ancestry import DelegationAncestry
from harness.delegation.worker_mode import WorkerMode
from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget
from harness.delegation.workflow_invocation_planner import WorkflowInvocationPlanner
from harness.expression.builtin_attribute_reader import BuiltinAttributeReader
from harness.expression.expression_evaluating import ExpressionEvaluating
from harness.expression.expression_resolver import ExpressionResolver
from harness.expression.filter_resolver import FilterResolver
from harness.expression.filtered_expression_evaluator import FilteredExpressionEvaluator
from harness.expression.interpolator import Interpolator
from harness.expression.nested_component_accessor import NestedComponentAccessor
from harness.flow.flow_config_extractor import FlowConfigExtractor
from harness.flow.flow_definition_assembler import FlowDefinitionAssembler
from harness.flow.flow_definition_resolver import FlowDefinitionResolver
from harness.flow.flow_definition_validator import FlowDefinitionValidator
from harness.flow.flow_engine_assembly import FlowEngineAssembly
from harness.flow.flow_loader import FlowLoader
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.flow.policy_applying_flow_loader import PolicyApplyingFlowLoader
from harness.graph.dag_runner import DAGRunner
from harness.graph.directed_graph_factory import DirectedGraphFactory
from harness.graph.group_dependency_expander import GroupDependencyExpander
from harness.graph.incoming_edge_checker import IncomingEdgeChecker
from harness.graph.kahn_cycle_detector import KahnCycleDetector
from harness.identity.local_nested_identity_qualifier import (
    LocalNestedIdentityQualifier,
)
from harness.include.condition_scoped_include_group_runtime_rebaser import (
    ConditionScopedIncludeGroupRuntimeRebaser,
)
from harness.include.dataclass_include_alias_group_members_appender import (
    DataclassIncludeAliasGroupMembersAppender,
)
from harness.include.dynamic_include_alias_groups_assembler import (
    DynamicIncludeAliasGroupsAssembler,
)
from harness.include.dynamic_include_alias_groups_selector import (
    DynamicIncludeAliasGroupsSelector,
)
from harness.include.dynamic_include_group_hierarchy_resolver import (
    DynamicIncludeGroupHierarchyResolver,
)
from harness.include.include_alias_collision_validator import (
    IncludeAliasCollisionValidator,
)
from harness.include.include_alias_group_entry_parser import (
    IncludeAliasGroupEntryParser,
)
from harness.include.include_alias_group_finder import IncludeAliasGroupFinder
from harness.include.include_alias_group_for_each_normalizer import (
    IncludeAliasGroupForEachNormalizer,
)
from harness.include.include_alias_group_for_each_parser import (
    IncludeAliasGroupForEachParser,
)
from harness.include.include_alias_group_input_bindings_normalizer import (
    IncludeAliasGroupInputBindingsNormalizer,
)
from harness.include.include_alias_group_snapshot_parser import (
    IncludeAliasGroupSnapshotParser,
)
from harness.include.include_cycle_validator import IncludeCycleValidator
from harness.include.include_group_dynamic_checker import IncludeGroupDynamicChecker
from harness.include.include_group_membership_resolver import (
    IncludeGroupMembershipResolver,
)
from harness.include.include_group_opacity_validator import IncludeGroupOpacityValidator
from harness.include.include_group_readiness_checker import IncludeGroupReadinessChecker
from harness.include.include_group_templates_selector import (
    IncludeGroupTemplatesSelector,
)
from harness.include.include_resolver_factory import IncludeResolverFactory
from harness.include.include_structure_validator import IncludeStructureValidator
from harness.include.included_workflow_dependencies_resolver import (
    IncludedWorkflowDependenciesResolver,
)
from harness.include.included_workflow_invocation_context_builder import (
    IncludedWorkflowInvocationContextBuilder,
)
from harness.include.included_workflow_step_identity_resolver import (
    IncludedWorkflowStepIdentityResolver,
)
from harness.include.included_workflow_steps_resolver import (
    IncludedWorkflowStepsResolver,
)
from harness.include.nested_include_group_runtime_builder import (
    NestedIncludeGroupRuntimeBuilder,
)
from harness.include.owned_include_dependencies_rebaser import (
    OwnedIncludeDependenciesRebaser,
)
from harness.include.recursive_dynamic_include_group_expander import (
    RecursiveDynamicIncludeGroupExpander,
)
from harness.include.recursive_dynamic_include_group_materializer import (
    RecursiveDynamicIncludeGroupMaterializer,
)
from harness.include.runtime_include_group_dynamic_checker import (
    RuntimeIncludeGroupDynamicChecker,
)
from harness.include.runtime_include_identity_qualifier import (
    RuntimeIncludeIdentityQualifier,
)
from harness.include.workflow_include_runtime_parser import WorkflowIncludeRuntimeParser
from harness.interpolation.interpolation_error_factory import InterpolationErrorFactory
from harness.iteration.for_each_declaration_parser import ForEachDeclarationParser
from harness.iteration.for_each_items_resolver import ForEachItemsResolver
from harness.iteration.for_each_reference_parser import ForEachReferenceParser
from harness.iteration.for_each_source_identity_resolver import (
    ForEachSourceIdentityResolver,
)
from harness.metric.co_located_metric_collection_decoder import (
    CoLocatedMetricCollectionDecoder,
)
from harness.metric.co_located_metric_declaration import CoLocatedMetricDeclaration
from harness.metric.co_located_metric_dependency_rebaser import (
    CoLocatedMetricDependencyRebaser,
)
from harness.metric.co_located_metric_dependency_resolver import (
    CoLocatedMetricDependencyResolver,
)
from harness.metric.co_located_metric_normalizer import CoLocatedMetricNormalizer
from harness.metric.co_located_metric_owner_validator import (
    CoLocatedMetricOwnerValidator,
)
from harness.metric.co_located_metric_source_validator import (
    CoLocatedMetricSourceValidator,
)
from harness.metric.co_located_metric_step_expander import CoLocatedMetricStepExpander
from harness.metric.co_located_metrics_clearer import CoLocatedMetricsClearer
from harness.metric.dataclass_co_located_metrics_replacer import (
    DataclassCoLocatedMetricsReplacer,
)
from harness.metric.effective_metric_plan_resolver import EffectiveMetricPlanResolver
from harness.metric.effective_metric_scoring_applier import (
    EffectiveMetricScoringApplier,
)
from harness.metric.included_metric_calculation_resolver import (
    IncludedMetricCalculationResolver,
)
from harness.metric.metric_declaration import MetricDeclaration
from harness.metric.metric_declaration_decoder import MetricDeclarationDecoder
from harness.metric.metric_override_applier import MetricOverrideApplier
from harness.metric.metric_step_contract_assembling import MetricStepContractAssembler
from harness.metric.metric_step_shape_validator import MetricStepShapeValidator
from harness.metric.rule_metric_identity_validator import RuleMetricIdentityValidator
from harness.metric_assessment.calculated_metric_assessment_renderer import (
    CalculatedMetricAssessmentRenderer,
)
from harness.metric_assessment.classification_metric_assessment_resolver import (
    ClassificationMetricAssessmentResolver,
)
from harness.metric_assessment.classification_record_assessment_decoder import (
    ClassificationRecordAssessmentDecoder,
)
from harness.metric_assessment.source_metric_assessment_resolver import (
    SourceMetricAssessmentResolver,
)
from harness.operation.comparison_operation_parser import ComparisonOperationParser
from harness.operation.logical_operation_name_validator import (
    LogicalOperationNameValidator,
)
from harness.operation.operation_inputs_resolver import OperationInputsResolver
from harness.operation.operation_registration_resolving import (
    OperationRegistrationResolving,
)
from harness.operation.operation_registry import OperationRegistry
from harness.output.data_output_validator import DataOutputValidator
from harness.output.file_output_validator import FileOutputValidator
from harness.output.output_validating import OutputValidating
from harness.output.resolved_outputs_applier import ResolvedOutputsApplier
from harness.path.nested_path_resolver import NestedPathResolver
from harness.path.path_builder import PathBuilder
from harness.path.path_checking import PathChecker
from harness.path.prompt_file_path_resolver import PromptFilePathResolver
from harness.prompt.output_schema_prompt_annotator import OutputSchemaPromptAnnotator
from harness.prompt.prompt_content_resolver import PromptContentResolver
from harness.prompt.prompt_file_loader import PromptFileLoader
from harness.prompt.resolved_prompt_applier import ResolvedPromptApplier
from harness.review.review_policy_loading import ReviewPolicyLoading
from harness.rule.combined_rule_presentation import CombinedRulePresentation
from harness.rule.included_rule_workflow import IncludedRuleWorkflow
from harness.rule.rule_additional_info_output_provider import (
    RuleAdditionalInfoOutputProvider,
)
from harness.rule.rule_assessment_declaration import RuleAssessmentDeclaration
from harness.rule.rule_assessment_output_provider import RuleAssessmentOutputProvider
from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_match_validator import RuleMatchValidator
from harness.rule.rule_step_contract_resolver import RuleStepContractResolver
from harness.rule.rule_validating_flow_definition_validator import (
    RuleValidatingFlowDefinitionValidator,
)
from harness.rule.rule_workflow_structure_validator import (
    RuleWorkflowStructureValidator,
)
from harness.rule.rule_workflow_validation_plan_validator import (
    RuleWorkflowValidationPlanValidator,
)
from harness.rule.rule_workflow_validation_planner import (
    RuleWorkflowValidationPlanner,
)
from harness.rule.rule_workflow_validation_scope_validator import (
    RuleWorkflowValidationScopeValidator,
)
from harness.rule.rule_workflow_validator import RuleWorkflowValidator
from harness.run.event_appender import EventAppender, EventSerializer, POSIXFileAppender
from harness.run.event_replayer import EventParser, EventReplayer
from harness.run.run_state_reconstructor_factory import make_run_state_reconstructor
from harness.schema.json_schema_validating import JsonSchemaValidator
from harness.schema.output_schema_declaration_validator import (
    OutputSchemaDeclarationValidator,
)
from harness.schema.output_schema_description_collector import (
    OutputSchemaDescriptionCollector,
)
from harness.schema.output_schema_file_loader import OutputSchemaFileLoader
from harness.schema.output_schema_reference_resolver import (
    OutputSchemaReferenceResolver,
)
from harness.schema.output_schema_resolver import OutputSchemaResolver
from harness.schema.resolved_output_schema_applier import ResolvedOutputSchemaApplier
from harness.schema.schema_resolving import SchemaResolver
from harness.schema.schema_validator import SchemaValidator
from harness.schema_references.operation_output_specs_resolver_factory import (
    OperationOutputSpecsResolverFactory,
)
from harness.scoring_policy.metric_declaration_scoring_applier import (
    MetricDeclarationScoringApplier,
)
from harness.scoring_policy.scoring_policy_scope_applier import (
    ScoringPolicyScopeApplier,
)
from harness.scoring_policy.step_scoring_applier import StepScoringApplier
from harness.script.resolved_script_file_applier import ResolvedScriptFileApplier
from harness.script.script_file_resolver import ScriptFileResolver
from harness.serialization.json_loading import JsonLoader
from harness.serialization.list_model_decoder import ListModelDecoder
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.serialization.pydantic_type_adapter_decoder import (
    PydanticTypeAdapterDecoder,
)
from harness.serialization.structured_mode_resolver import StructuredModeResolver
from harness.step.agent_step_shape_validator import AgentStepShapeValidator
from harness.step.authored_step_builder import AuthoredStepBuilder
from harness.step.batch_step_presentation_builder import BatchStepPresentationBuilder
from harness.step.batch_step_presentation_resolver import BatchStepPresentationResolver
from harness.step.command_step_shape_validator import CommandStepShapeValidator
from harness.step.command_step_value_validator import CommandStepValueValidator
from harness.step.conditional_step_instance_builder import (
    ConditionalStepInstanceBuilder,
)
from harness.step.dataclass_step_dependencies_replacer import (
    DataclassStepDependenciesReplacer,
)
from harness.step.delegate_step_shape_validator import DelegateStepShapeValidator
from harness.step.operation_step_contract_resolver import OperationStepContractResolver
from harness.step.operation_step_shape_validator import OperationStepShapeValidator
from harness.step.resolved_step_resources_applier import ResolvedStepResourcesApplier
from harness.step.resolved_step_resources_factory import ResolvedStepResourcesFactory
from harness.step.script_step_shape_validator import ScriptStepShapeValidator
from harness.step.script_step_value_validator import ScriptStepValueValidator
from harness.step.step_builder import StepBuilder
from harness.step.step_combined_presentation_checker import (
    StepCombinedPresentationChecker,
)
from harness.step.step_condition_applier import StepConditionApplier
from harness.step.step_declaration_factory import StepDeclarationFactory
from harness.step.step_declaring_file_resolver import StepDeclaringFileResolver
from harness.step.step_dependency_checker import StepDependencyChecker
from harness.step.step_dependency_graph_factory import StepDependencyGraphFactory
from harness.step.step_executable_resolver import StepExecutableResolver
from harness.step.step_field_validator_registration import (
    StepFieldValidatorRegistration,
)
from harness.step.step_for_each_declaration_resolver import (
    StepForEachDeclarationResolver,
)
from harness.step.step_graph_validator import StepGraphValidator
from harness.step.step_identity_resolver import StepIdentityResolver
from harness.step.step_instance_builder import StepInstanceBuilder
from harness.step.step_instance_expander import StepInstanceExpander
from harness.step.step_output_expression_resolver import StepOutputExpressionResolver
from harness.step.step_output_path_parser import StepOutputPathParser
from harness.step.step_output_reference_parser import StepOutputReferenceParser
from harness.step.step_output_reference_resolver import StepOutputReferenceResolver
from harness.step.step_prompt_augmenter import StepPromptAugmenter
from harness.step.step_readiness_checker import StepReadinessChecker
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapper
from harness.step.step_shape_validator import StepShapeValidator
from harness.step.step_source_annotator import StepSourceAnnotator
from harness.step.step_source_collector import StepSourceCollector
from harness.step.step_status_checker import StepStatusChecker
from harness.step.unique_step_identity_validator import UniqueStepIdentityValidator
from harness.template.registered_template_value_renderer import (
    RegisteredTemplateValueRenderer,
)
from harness.template.scalar_template_value_renderer import ScalarTemplateValueRenderer
from harness.template.template_value_renderer_registration import (
    TemplateValueRendererRegistration,
)
from harness.validation.strict_value_comparator import StrictValueComparator
from harness.validation.unique_string_validator import UniqueStringValidator
from harness.workflow.authored_workflow_outputs import AuthoredWorkflowOutputs
from harness.workflow.dynamic_workflow_materialization_builder import (
    DynamicWorkflowMaterializationBuilder,
)
from harness.workflow.dynamic_workflow_steps_resolver import (
    DynamicWorkflowStepsResolver,
)
from harness.workflow.hierarchical_dynamic_workflow_materializer import (
    HierarchicalDynamicWorkflowMaterializer,
)
from harness.workflow.materialized_workflow_instances_collector import (
    MaterializedWorkflowInstancesCollector,
)
from harness.workflow.step_output_workflow_input_binding_normalizer import (
    StepOutputWorkflowInputBindingNormalizer,
)
from harness.workflow.uses_resolver import UsesResolver
from harness.workflow.workflow_alias_results import WorkflowAliasResults
from harness.workflow.workflow_alias_results_template_value_renderer import (
    WorkflowAliasResultsTemplateValueRenderer,
)
from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory
from harness.workflow.workflow_catalog_resolving import WorkflowCatalogResolving
from harness.workflow.workflow_config_resource_loader import (
    WorkflowConfigResourceLoader,
)
from harness.workflow.workflow_execution_declaration import WorkflowExecutionDeclaration
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_expression_parser import WorkflowExpressionParser
from harness.workflow.workflow_input_binding_snapshot_parser import (
    WorkflowInputBindingSnapshotParser,
)
from harness.workflow.workflow_input_bindings_resolver import (
    WorkflowInputBindingsResolver,
)
from harness.workflow.workflow_output_declaration_parser import (
    WorkflowOutputDeclarationParser,
)
from harness.workflow.workflow_output_declaration_resolver import (
    WorkflowOutputDeclarationResolver,
)
from harness.workflow.workflow_package_root_locator import WorkflowPackageRootLocator
from harness.workflow.workflow_presentation_declaration import (
    WorkflowPresentationDeclaration,
)
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode
from harness.workflow.workflow_resource_directory import WorkflowResourceDirectory
from harness.workflow.workflow_resource_path_classifier import (
    WorkflowResourcePathClassifier,
)
from harness.workflow.workflow_resource_path_resolver import (
    WorkflowResourcePathResolver,
)
from harness.workflow.workflow_resource_reference_factory import (
    WorkflowResourceReferenceFactory,
)
from harness.workflow.workflow_result_envelope_serializer import (
    WorkflowResultEnvelopeSerializer,
)
from harness.workflow.workflow_results_visibility_selector import (
    WorkflowResultsVisibilitySelector,
)
from harness.workflow.workflow_step_context_resolver import WorkflowStepContextResolver
from pydantic import TypeAdapter
from scoring.yaml_config_file_loader import YamlConfigFileLoader
from scoring.yaml_loader import PyYamlLoader
from serialization.json_serializer import JsonSerializer
from serialization.jsonschema_error_formatter import format_schema_errors
from utils.debug_logger import DebugLogger
from utils.prompt_builder import PlainTextFileReader

"""
solid-name: FlowEngineAssemblyFactory
solid-category: service
solid-spec: [SPEC-030, SPEC-035]
solid-description: Provides a ready-to-use flow execution engine with workflow loading, validation, orchestration, and event services.
"""


class FlowEngineAssemblyFactory:
    def build(
        self,
        command_allowlist_resolver: CommandAllowlistResolving | None = None,
        workflow_catalog_resolver: WorkflowCatalogResolving | None = None,
        operation_registry: OperationRegistrationResolving | None = None,
        review_policy_loader: ReviewPolicyLoading | None = None,
        template_renderers: list[TemplateValueRendererRegistration] | None = None,
        parallel_delegate: Callable[[], WorkerMode] | None = None,
        delegation_ancestry: DelegationAncestry | None = None,
    ) -> FlowEngineAssembly:
        allowlist_resolver = command_allowlist_resolver or CommandAllowlistResolver()
        catalog_resolver = workflow_catalog_resolver or WorkflowCatalogFactory().make()
        logger = GateLogger(DebugLogger())
        yaml_file_loader = YamlConfigFileLoader(loader=PyYamlLoader(), logger=logger)
        json_file_loader = YamlConfigFileLoader(loader=JsonLoader(), logger=logger)
        path_builder = PathBuilder()
        error_factory = FlowValidationErrorFactory()
        agent_step_shape_validator = AgentStepShapeValidator(error_factory)
        registered_operations = operation_registry or OperationRegistry(
            registrations=[],
            name_validator=LogicalOperationNameValidator(),
            error_factory=error_factory,
        )
        package_root_locator = WorkflowPackageRootLocator()
        resource_path_classifier = WorkflowResourcePathClassifier()
        prompt_reference_factory = WorkflowResourceReferenceFactory(
            resource_path_classifier,
            WorkflowResourceDirectory.PROMPTS,
        )
        schema_reference_factory = WorkflowResourceReferenceFactory(
            resource_path_classifier,
            WorkflowResourceDirectory.SCHEMAS,
        )
        steps_reference_factory = WorkflowResourceReferenceFactory(
            resource_path_classifier,
            WorkflowResourceDirectory.STEPS,
        )
        subflow_reference_factory = WorkflowResourceReferenceFactory(
            resource_path_classifier,
            WorkflowResourceDirectory.SUBFLOWS,
        )
        script_reference_factory = WorkflowResourceReferenceFactory(
            resource_path_classifier,
            WorkflowResourceDirectory.SCRIPTS,
        )
        resource_path_resolver = WorkflowResourcePathResolver(
            package_root_locator=package_root_locator,
            error_factory=error_factory,
        )
        json_resource_loader = WorkflowConfigResourceLoader(
            file_loader=json_file_loader,
            path_resolver=resource_path_resolver,
        )
        yaml_resource_loader = WorkflowConfigResourceLoader(
            file_loader=yaml_file_loader,
            path_resolver=resource_path_resolver,
        )
        source_annotator = StepSourceAnnotator()
        workflow_expression_parser = WorkflowExpressionParser()
        condition_parser = ConditionParser(
            composition_parser=CompositionConditionParser(),
            comparison_parser=ComparisonConditionParser(
                expression_parser=workflow_expression_parser,
                operation_parser=ComparisonOperationParser(error_factory),
            ),
        )
        interpolation_error_factory = InterpolationErrorFactory()
        step_output_reference_parser = StepOutputReferenceParser()
        step_output_path_parser = StepOutputPathParser(step_output_reference_parser)
        condition_references = StepReferenceExpressionMapper(step_output_path_parser)
        collection_source_reference_parser = CollectionSourceReferenceParser(
            step_reference_parser=step_output_reference_parser,
        )
        output_schema_file_loader = OutputSchemaFileLoader(
            resource_loader=json_resource_loader,
            reference_factory=schema_reference_factory,
            error_factory=error_factory,
        )
        workflow_output_parser = WorkflowOutputDeclarationParser(
            decoder=PydanticModelDecoder(
                model_type=AuthoredWorkflowOutputs,
            ),
            declaration_resolver=WorkflowOutputDeclarationResolver(
                expression_parser=workflow_expression_parser,
                reference_parser=step_output_reference_parser,
                schema_loader=output_schema_file_loader,
            ),
        )
        for_each_reference_parser = ForEachReferenceParser(
            expression_parser=workflow_expression_parser,
            reference_parser=step_output_reference_parser,
        )
        for_each_declaration_parser = ForEachDeclarationParser(
            reference_parser=for_each_reference_parser,
            expression_parser=workflow_expression_parser,
        )
        include_runtime_parser = WorkflowIncludeRuntimeParser(
            condition_parser=condition_parser,
            for_each_parser=for_each_declaration_parser,
            expression_parser=workflow_expression_parser,
            execution_resolver=StructuredModeResolver(
                decoder=PydanticModelDecoder(
                    model_type=WorkflowExecutionDeclaration,
                ),
                field="execution",
                description="workflow include execution",
            ),
            presentation_resolver=StructuredModeResolver(
                decoder=PydanticModelDecoder(
                    model_type=WorkflowPresentationDeclaration,
                ),
                field="presentation",
                description="workflow include presentation",
            ),
            error_factory=error_factory,
        )
        step_output_reference_resolver = StepOutputReferenceResolver[object](
            interpolation_error_factory
        )
        nested_value_resolver = NestedPathResolver(
            component_accessor=NestedComponentAccessor(
                attribute_reader=BuiltinAttributeReader()
            ),
            error_factory=interpolation_error_factory,
        )
        unfiltered_expression_resolver = ExpressionResolver(
            step_output_resolver=StepOutputExpressionResolver(
                reference_parser=step_output_path_parser,
                reference_resolver=step_output_reference_resolver,
                error_factory=interpolation_error_factory,
                nested_value_resolver=nested_value_resolver,
            ),
            nested_value_resolver=nested_value_resolver,
            error_factory=interpolation_error_factory,
        )
        expression_resolver: ExpressionEvaluating = FilteredExpressionEvaluator(
            expression_evaluator=unfiltered_expression_resolver,
            filter_resolver=FilterResolver(),
        )
        value_renderer = RegisteredTemplateValueRenderer(
            registrations=[
                *(template_renderers or []),
                TemplateValueRendererRegistration(
                    value_type=WorkflowAliasResults,
                    renderer=WorkflowAliasResultsTemplateValueRenderer(
                        envelope_serializer=WorkflowResultEnvelopeSerializer(),
                        json_serializer=JsonSerializer(),
                    ),
                ),
            ],
            default_renderer=ScalarTemplateValueRenderer(),
        )
        interpolator = Interpolator(
            evaluator=expression_resolver, value_renderer=value_renderer
        )
        authored_steps = AuthoredStepBuilder(
            interpolator, StepCombinedPresentationChecker(), value_renderer
        )
        graph_factory = DirectedGraphFactory()
        cycle_detector = KahnCycleDetector(IncomingEdgeChecker())
        step_identity_resolver = StepIdentityResolver(error_factory)
        dependency_validator = StepGraphValidator(
            identity_validator=UniqueStepIdentityValidator(
                step_identity_resolver,
                UniqueStringValidator(error_factory),
            ),
            graph_factory=StepDependencyGraphFactory(
                identity_resolver=step_identity_resolver,
                graph_factory=graph_factory,
                error_factory=error_factory,
            ),
            cycle_detector=cycle_detector,
            error_factory=error_factory,
        )
        include_structure_validator = IncludeStructureValidator(
            alias_collision_validator=IncludeAliasCollisionValidator(error_factory),
            group_opacity_validator=IncludeGroupOpacityValidator(
                membership_resolver=IncludeGroupMembershipResolver(),
                error_factory=error_factory,
            ),
            include_cycle_validator=IncludeCycleValidator(
                graph_factory=graph_factory,
                cycle_detector=cycle_detector,
                error_factory=error_factory,
            ),
        )

        uses_resolver = UsesResolver(
            resource_loader=yaml_resource_loader,
            reference_factory=steps_reference_factory,
            package_root_locator=package_root_locator,
            path_builder=path_builder,
            error_factory=error_factory,
        )
        include_resolver = IncludeResolverFactory(
            condition_qualifier=StepConditionQualifier(
                parser=condition_parser,
                mapper=condition_references,
                serializer=make_condition_serializer(),
                identity=LocalNestedIdentityQualifier(),
            ),
            file_loader=yaml_file_loader,
            resource_loader=yaml_resource_loader,
            catalog_resolver=catalog_resolver,
            source_annotator=source_annotator,
            runtime_parser=include_runtime_parser,
            path_builder=path_builder,
            subflow_reference_factory=subflow_reference_factory,
            output_parser=workflow_output_parser,
            error_factory=error_factory,
            review_policy_loader=review_policy_loader,
            parallel_delegate=parallel_delegate or (lambda: WorkerMode.SESSION),
            ancestry=delegation_ancestry,
        ).make()
        step_resources_factory = ResolvedStepResourcesFactory()
        step_resources_applier = ResolvedStepResourcesApplier()
        prompt_resolver = PromptContentResolver(
            path_resolver=PromptFilePathResolver(
                path_builder=path_builder,
                resource_path_resolver=resource_path_resolver,
                reference_factory=prompt_reference_factory,
            ),
            prompt_loader=PromptFileLoader(
                reader=PlainTextFileReader(),
                error_factory=error_factory,
            ),
            prompt_applier=ResolvedPromptApplier(
                resources_factory=step_resources_factory,
                resources_applier=step_resources_applier,
            ),
        )
        schema_resolver = OutputSchemaResolver(
            declaring_file_resolver=StepDeclaringFileResolver(path_builder),
            output_collection_resolver=OutputCollectionResolver(
                schema_reference_resolver=OutputSchemaReferenceResolver(
                    declaration_validator=OutputSchemaDeclarationValidator(
                        error_factory
                    ),
                    schema_loader=output_schema_file_loader,
                    schema_applier=ResolvedOutputSchemaApplier(),
                    identity_resolver=step_identity_resolver,
                )
            ),
            outputs_applier=ResolvedOutputsApplier(
                resources_factory=step_resources_factory,
                resources_applier=step_resources_applier,
            ),
        )
        dynamic_group_checker = IncludeGroupDynamicChecker()
        group_dependency_expander = GroupDependencyExpander(IncludeAliasGroupFinder())
        base_flow_loader = FlowLoader(
            file_loader=yaml_file_loader,
            definition_resolver=FlowDefinitionResolver(
                output_parser=workflow_output_parser,
                config_extractor=FlowConfigExtractor(),
                condition_parser=condition_parser,
                path_builder=path_builder,
                source_annotator=source_annotator,
                source_collector=StepSourceCollector(),
                uses_resolver=StepCollectionUsesResolver(uses_resolver),
                include_resolver=include_resolver,
                alias_group_snapshot_parser=IncludeAliasGroupSnapshotParser(
                    group_parser=IncludeAliasGroupEntryParser(
                        binding_parser=WorkflowInputBindingSnapshotParser(
                            workflow_expression_parser
                        ),
                        condition_parser=condition_parser,
                        for_each_parser=IncludeAliasGroupForEachParser(
                            for_each_declaration_parser
                        ),
                        rule_workflow_decoder=PydanticModelDecoder(
                            model_type=IncludedRuleWorkflow,
                        ),
                        combined_presentation_decoder=PydanticModelDecoder(
                            model_type=CombinedRulePresentation,
                        ),
                        execution_resolver=StructuredModeResolver(
                            decoder=PydanticModelDecoder(
                                model_type=WorkflowExecutionDeclaration,
                            ),
                            field="execution",
                            description="workflow snapshot execution",
                        ),
                        presentation_resolver=StructuredModeResolver(
                            decoder=PydanticModelDecoder(
                                model_type=WorkflowPresentationDeclaration,
                            ),
                            field="presentation",
                            description="workflow snapshot presentation",
                        ),
                        output_parser=workflow_output_parser,
                        error_factory=error_factory,
                        delegation_decoder=PydanticModelDecoder(
                            model_type=WorkflowDelegationTarget,
                        ),
                        execution_default=WorkflowExecutionMode.GRANULAR,
                        presentation_default=WorkflowPresentationMode.INDIVIDUAL,
                    )
                ),
                script_file_resolver=ScriptFileResolver(
                    declaring_file_resolver=StepDeclaringFileResolver(path_builder),
                    resource_path_resolver=resource_path_resolver,
                    reference_factory=script_reference_factory,
                    script_file_applier=ResolvedScriptFileApplier(
                        resources_factory=step_resources_factory,
                        resources_applier=step_resources_applier,
                    ),
                ),
                prompt_resolver=prompt_resolver,
                schema_resolver=schema_resolver,
                prompt_annotator=OutputSchemaPromptAnnotator(
                    description_collector=OutputSchemaDescriptionCollector(
                        JsonSerializer()
                    ),
                    prompt_augmenter=StepPromptAugmenter(),
                ),
                step_mapper=StepDeclarationFactory(
                    condition_parser=condition_parser,
                    for_each_parser=for_each_declaration_parser,
                    co_located_metric_decoder=CoLocatedMetricCollectionDecoder(
                        decoder=PydanticModelDecoder(
                            model_type=CoLocatedMetricDeclaration,
                        ),
                        condition_parser=condition_parser,
                        reducer_decoder=CollectionMetricReducerDecoderFactory().build(
                            expression_parser=workflow_expression_parser,
                            condition_parser=condition_parser,
                            error_factory=error_factory,
                        ),
                        contract_assembler=MetricStepContractAssembler(),
                        source_validator=CoLocatedMetricSourceValidator(
                            expression_parser=workflow_expression_parser,
                            reference_parser=collection_source_reference_parser,
                        ),
                        error_factory=error_factory,
                    ),
                    rule_step_contract_resolver=RuleStepContractResolver(
                        metric_decoder=MetricDeclarationDecoder(
                            decoder=PydanticModelDecoder(
                                model_type=MetricDeclaration,
                            ),
                            expression_parser=workflow_expression_parser,
                            reference_parser=collection_source_reference_parser,
                            condition_parser=condition_parser,
                            reducer_decoder=CollectionMetricReducerDecoderFactory().build(
                                expression_parser=workflow_expression_parser,
                                condition_parser=condition_parser,
                                error_factory=error_factory,
                            ),
                            contract_assembler=MetricStepContractAssembler(),
                            error_factory=error_factory,
                        ),
                        additional_info_output=RuleAdditionalInfoOutputProvider(),
                        assessment_decoder=PydanticModelDecoder(
                            model_type=RuleAssessmentDeclaration,
                        ),
                        assessment_outputs=RuleAssessmentOutputProvider(
                            RuleAdditionalInfoOutputProvider()
                        ),
                        error_factory=error_factory,
                    ),
                    operation_step_contract_resolver=OperationStepContractResolver(
                        registry=registered_operations,
                        expression_parser=workflow_expression_parser,
                        output_specs_resolver=OperationOutputSpecsResolverFactory().make(
                            error_factory
                        ),
                        error_factory=error_factory,
                    ),
                ),
                metric_normalizer=CoLocatedMetricNormalizer(
                    owner_validator=CoLocatedMetricOwnerValidator(error_factory),
                    membership_resolver=IncludeGroupMembershipResolver(),
                    step_expander=CoLocatedMetricStepExpander(
                        additional_info_output=RuleAdditionalInfoOutputProvider(),
                    ),
                    metrics_clearer=CoLocatedMetricsClearer(
                        metrics_replacer=DataclassCoLocatedMetricsReplacer(),
                    ),
                    group_members_appender=(
                        DataclassIncludeAliasGroupMembersAppender()
                    ),
                    dependency_rebaser=CoLocatedMetricDependencyRebaser(
                        membership_resolver=IncludeGroupMembershipResolver(),
                        dependency_resolver=(CoLocatedMetricDependencyResolver()),
                        dependency_replacer=DataclassStepDependenciesReplacer(),
                    ),
                ),
                rule_decoder=PydanticModelDecoder(
                    model_type=RuleDeclaration,
                ),
                execution_resolver=StructuredModeResolver(
                    decoder=PydanticModelDecoder(
                        model_type=WorkflowExecutionDeclaration,
                    ),
                    field="execution",
                    description="workflow execution",
                ),
                presentation_resolver=StructuredModeResolver(
                    decoder=PydanticModelDecoder(
                        model_type=WorkflowPresentationDeclaration,
                    ),
                    field="presentation",
                    description="workflow presentation",
                ),
            ),
            definition_validator=RuleValidatingFlowDefinitionValidator(
                delegate=FlowDefinitionValidator(
                    step_shape_validator=StepShapeValidator(
                        registrations=[
                            StepFieldValidatorRegistration(
                                "agent",
                                agent_step_shape_validator,
                            ),
                            StepFieldValidatorRegistration(
                                "metric",
                                MetricStepShapeValidator(
                                    model_owned_validator=agent_step_shape_validator,
                                    error_factory=error_factory,
                                ),
                            ),
                            StepFieldValidatorRegistration(
                                "script",
                                ScriptStepShapeValidator(
                                    ScriptStepValueValidator(error_factory),
                                    error_factory,
                                ),
                            ),
                            StepFieldValidatorRegistration(
                                "command",
                                CommandStepShapeValidator(
                                    CommandStepValueValidator(error_factory),
                                    error_factory,
                                ),
                            ),
                            StepFieldValidatorRegistration(
                                "delegate",
                                DelegateStepShapeValidator(error_factory),
                            ),
                            StepFieldValidatorRegistration(
                                "operation",
                                OperationStepShapeValidator(error_factory),
                            ),
                        ],
                        default=agent_step_shape_validator,
                    ),
                    command_allowlist_resolver=allowlist_resolver,
                    command_allowlist_validator=CommandAllowlistValidator(
                        executable_resolver=StepExecutableResolver(),
                        error_factory=error_factory,
                    ),
                    dependency_validator=dependency_validator,
                    include_validator=include_structure_validator,
                    for_each_validator=CollectionReferenceValidatorFactory().make(
                        error_factory
                    ),
                ),
                rule_validator=RuleWorkflowValidator(
                    planner=RuleWorkflowValidationPlanner(),
                    plan_validator=RuleWorkflowValidationPlanValidator(
                        scope_validator=RuleWorkflowValidationScopeValidator(
                            match_validator=RuleMatchValidator(error_factory),
                            structure_validator=RuleWorkflowStructureValidator(
                                error_factory
                            ),
                            metric_identity_validator=RuleMetricIdentityValidator(
                                UniqueStringValidator(error_factory)
                            ),
                        ),
                        error_factory=error_factory,
                    ),
                ),
            ),
            definition_assembler=FlowDefinitionAssembler(
                group_dependency_expander=group_dependency_expander,
                dynamic_group_checker=dynamic_group_checker,
                dynamic_groups=DynamicIncludeAliasGroupsAssembler(
                    selector=DynamicIncludeAliasGroupsSelector(dynamic_group_checker),
                    for_each=IncludeAliasGroupForEachNormalizer(
                        ForEachSourceIdentityResolver()
                    ),
                    input_bindings=IncludeAliasGroupInputBindingsNormalizer(
                        binding=StepOutputWorkflowInputBindingNormalizer(
                            reference_parser=step_output_reference_parser,
                            source_identity=ForEachSourceIdentityResolver(),
                        )
                    ),
                ),
                step_builder=StepBuilder(),
            ),
            error_factory=error_factory,
        )
        flow_loader = (
            base_flow_loader
            if review_policy_loader is None
            else PolicyApplyingFlowLoader(
                delegate=base_flow_loader,
                policy_loader=review_policy_loader,
                scoring_applier=EffectiveMetricScoringApplier(
                    scope_applier=ScoringPolicyScopeApplier(
                        plan_resolver=EffectiveMetricPlanResolver(
                            override_applier=MetricOverrideApplier(),
                            error_factory=error_factory,
                        ),
                        step_applier=StepScoringApplier(
                            MetricDeclarationScoringApplier()
                        ),
                    ),
                ),
            )
        )

        event_appender = EventAppender(
            serializer=EventSerializer(),
            file_appender=POSIXFileAppender(),
        )
        event_replayer = EventReplayer(
            parser=EventParser(),
            reconstructor=make_run_state_reconstructor(),
        )
        validators: dict[str, OutputValidating] = {
            "file": FileOutputValidator(path_checker=PathChecker()),
            "data": DataOutputValidator(
                schema_resolver=SchemaResolver(),
                json_schema=JsonSchemaValidator(format_errors=format_schema_errors),
            ),
        }
        strict_value_comparator = StrictValueComparator()
        condition_evaluator = ConditionEvaluator(
            declaration_evaluator=ConditionDeclarationEvaluator(),
            comparison_runtime=ConditionComparator(
                reference_resolver=ConditionReferenceResolver(
                    expression_evaluator=unfiltered_expression_resolver,
                ),
                value_matcher=ConditionValueMatcher(
                    comparator=strict_value_comparator,
                    collection_matcher=StrictCollectionValueMatcher(
                        strict_value_comparator
                    ),
                ),
            ),
        )
        dependency_checker = StepDependencyChecker()
        items_resolver = ForEachItemsResolver(
            reference_resolver=StepOutputReferenceResolver[list[object]](
                interpolation_error_factory
            ),
            expression_evaluator=expression_resolver,
        )
        input_bindings_resolver = WorkflowInputBindingsResolver(
            evaluator=expression_resolver,
        )
        invocation_context = IncludedWorkflowInvocationContextBuilder(
            input_bindings_resolver
        )
        workflow_step_context_resolver = WorkflowStepContextResolver(
            results_selector=WorkflowResultsVisibilitySelector()
        )
        included_step_identity_resolver = IncludedWorkflowStepIdentityResolver()
        runtime_identity_qualifier = RuntimeIncludeIdentityQualifier(
            included_step_identity_resolver
        )
        owned_dependency_rebaser = OwnedIncludeDependenciesRebaser(
            runtime_identity_qualifier
        )
        dynamic_step_resolver = DynamicWorkflowStepsResolver(
            materializer=HierarchicalDynamicWorkflowMaterializer(
                hierarchy_resolver=DynamicIncludeGroupHierarchyResolver(
                    RuntimeIncludeGroupDynamicChecker(dynamic_group_checker)
                ),
                group_expander=RecursiveDynamicIncludeGroupExpander(
                    group_materializer=RecursiveDynamicIncludeGroupMaterializer(
                        readiness_checker=IncludeGroupReadinessChecker(
                            dependency_checker
                        ),
                        items_resolver=items_resolver,
                        included_steps_resolver=IncludedWorkflowStepsResolver(
                            invocation_context=invocation_context,
                            identity_resolver=included_step_identity_resolver,
                            dependency_resolver=IncludedWorkflowDependenciesResolver(),
                            metric_calculation_resolver=IncludedMetricCalculationResolver(),
                            condition_references=condition_references,
                        ),
                        runtime_rebaser=ConditionScopedIncludeGroupRuntimeRebaser(
                            rebaser=NestedIncludeGroupRuntimeBuilder(
                                identity=runtime_identity_qualifier,
                                dependency_rebaser=owned_dependency_rebaser,
                            ),
                            identity_resolver=included_step_identity_resolver,
                            condition_references=condition_references,
                        ),
                        context_resolver=workflow_step_context_resolver,
                        template_selector=IncludeGroupTemplatesSelector(),
                        instance_collector=MaterializedWorkflowInstancesCollector(),
                        dependency_rebaser=owned_dependency_rebaser,
                        invocation_planner=WorkflowInvocationPlanner(
                            invocation_context, condition_evaluator
                        ),
                        conditions=condition_evaluator,
                    )
                ),
                result_builder=DynamicWorkflowMaterializationBuilder(),
            ),
            group_dependency_expander=group_dependency_expander,
        )
        return FlowEngineAssembly(
            flow_loader=flow_loader,
            event_appender=event_appender,
            event_replayer=event_replayer,
            dynamic_step_resolver=dynamic_step_resolver,
            dag_runner=DAGRunner(
                readiness_checker=StepReadinessChecker(
                    status_checker=StepStatusChecker(),
                    dependency_checker=dependency_checker,
                ),
                instance_expander=StepInstanceExpander(
                    items_resolver=items_resolver,
                    context_resolver=workflow_step_context_resolver,
                    instance_builder=ConditionalStepInstanceBuilder(
                        delegate=CollectionMetricStepInstanceBuilder(
                            delegate=StepInstanceBuilder(
                                authored_steps=authored_steps,
                                renderer=interpolator,
                                context_resolver=workflow_step_context_resolver,
                                operation_inputs_resolver=OperationInputsResolver(
                                    input_bindings_resolver
                                ),
                                batch_presentation_resolver=(
                                    BatchStepPresentationResolver(
                                        declaration_resolver=(
                                            StepForEachDeclarationResolver()
                                        ),
                                        presentation_builder=(
                                            BatchStepPresentationBuilder(
                                                expression_resolver
                                            )
                                        ),
                                    )
                                ),
                            ),
                            items_resolver=items_resolver,
                            evaluator=CollectionMetricEvaluatorFactory().build(
                                condition_evaluator=condition_evaluator,
                                expression_evaluator=expression_resolver,
                                nested_value_resolver=nested_value_resolver,
                                value_comparator=strict_value_comparator,
                                context_resolver=workflow_step_context_resolver,
                                error_factory=error_factory,
                            ),
                            context_resolver=workflow_step_context_resolver,
                            assessment_resolver=ClassificationMetricAssessmentResolver(
                                expressions=expression_resolver,
                                decoder=ListModelDecoder(
                                    item_decoder=ClassificationRecordAssessmentDecoder(
                                        decoder=PydanticTypeAdapterDecoder(
                                            TypeAdapter(list[MetricAdditionalInfo])
                                        )
                                    )
                                ),
                                fallback=SourceMetricAssessmentResolver(
                                    expressions=expression_resolver,
                                    decoder=PydanticTypeAdapterDecoder(
                                        TypeAdapter(list[MetricAdditionalInfo])
                                    ),
                                    fallback=CalculatedMetricAssessmentRenderer(),
                                ),
                            ),
                        ),
                        condition_applier=StepConditionApplier(
                            condition_evaluator,
                        ),
                        context_resolver=workflow_step_context_resolver,
                    ),
                ),
            ),
            condition_evaluator=condition_evaluator,
            interpolator=interpolator,
            schema_validator=SchemaValidator(validators=validators),
            authored_steps=authored_steps,
        )
