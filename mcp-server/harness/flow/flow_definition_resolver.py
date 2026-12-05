"""Resolves a raw workflow document and all composition resources."""

from harness.collection.step_collection_uses_resolving import (
    StepCollectionUsesResolving,
)
from harness.condition.condition_parsing import ConditionParsing
from harness.flow.flow_config_extractor import FlowConfigExtracting
from harness.flow.flow_def import FlowDef
from harness.include.include_alias_group_snapshot_parsing import (
    IncludeAliasGroupSnapshotParsing,
)
from harness.include.include_resolving import IncludeResolving
from harness.metric.co_located_metric_normalizing import CoLocatedMetricNormalizing
from harness.path.path_building import PathBuilding
from harness.prompt.output_schema_prompt_annotating import OutputSchemaPromptAnnotating
from harness.prompt.prompt_content_resolving import PromptContentResolving
from harness.rule.rule_declaration import RuleDeclaration
from harness.schema.output_schema_resolving import OutputSchemaResolving
from harness.script.script_file_resolving import ScriptFileResolving
from harness.serialization.structured_mode_resolver import StructuredModeResolver
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.step_declaration_mapping import StepDeclarationMapping
from harness.step.step_source_annotating import StepSourceAnnotating
from harness.step.step_source_collecting import StepSourceCollecting
from harness.workflow.workflow_execution_declaration import WorkflowExecutionDeclaration
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_output_declaration_parser import (
    WorkflowOutputDeclarationParser,
)
from harness.workflow.workflow_presentation_declaration import (
    WorkflowPresentationDeclaration,
)
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode

"""
solid-name: FlowDefinitionResolver
solid-category: service
solid-spec: [SPEC-030, SPEC-035, SPEC-039]
solid-description: Runs the ordered workflow composition and resource-resolution pipeline with source provenance.
"""


class FlowDefinitionResolver:
    def __init__(
        self,
        config_extractor: FlowConfigExtracting,
        condition_parser: ConditionParsing,
        path_builder: PathBuilding,
        source_annotator: StepSourceAnnotating,
        source_collector: StepSourceCollecting,
        uses_resolver: StepCollectionUsesResolving,
        include_resolver: IncludeResolving,
        alias_group_snapshot_parser: IncludeAliasGroupSnapshotParsing,
        script_file_resolver: ScriptFileResolving,
        prompt_resolver: PromptContentResolving,
        schema_resolver: OutputSchemaResolving,
        prompt_annotator: OutputSchemaPromptAnnotating,
        step_mapper: StepDeclarationMapping,
        metric_normalizer: CoLocatedMetricNormalizing,
        rule_decoder: StructuredModelDecoding[RuleDeclaration],
        output_parser: WorkflowOutputDeclarationParser,
        execution_resolver: StructuredModeResolver[
            WorkflowExecutionDeclaration,
            WorkflowExecutionMode,
        ],
        presentation_resolver: StructuredModeResolver[
            WorkflowPresentationDeclaration,
            WorkflowPresentationMode,
        ],
    ) -> None:
        self._config_extractor = config_extractor
        self._condition_parser = condition_parser
        self._path_builder = path_builder
        self._source_annotator = source_annotator
        self._source_collector = source_collector
        self._uses_resolver = uses_resolver
        self._include_resolver = include_resolver
        self._alias_group_snapshot_parser = alias_group_snapshot_parser
        self._script_file_resolver = script_file_resolver
        self._prompt_resolver = prompt_resolver
        self._schema_resolver = schema_resolver
        self._prompt_annotator = prompt_annotator
        self._step_mapper = step_mapper
        self._metric_normalizer = metric_normalizer
        self._rule_decoder = rule_decoder
        self._output_parser = output_parser
        self._execution_resolver = execution_resolver
        self._presentation_resolver = presentation_resolver

    def resolve(self, raw: dict, path: str, search_paths: list[str]) -> FlowDef:
        resolved_source_path = self._path_builder.build(path)
        source_path = str(resolved_source_path)
        workflow_id = raw.get("id") or resolved_source_path.stem
        execution = self._execution_resolver.resolve(
            raw,
            WorkflowExecutionMode.GRANULAR,
        )
        presentation = self._presentation_resolver.resolve(
            raw,
            WorkflowPresentationMode.INDIVIDUAL,
        )
        condition = (
            self._condition_parser.parse(raw["when"])
            if raw.get("when") is not None
            else None
        )
        declared_steps = self._source_annotator.annotate(
            self._config_extractor.extract_steps(raw),
            source_path,
        )
        top_level_steps = self._uses_resolver.resolve(
            declared_steps, path, search_paths
        )
        top_level_step_ids = {step["id"] for step in top_level_steps if "id" in step}
        inclusion = self._include_resolver.resolve(
            top_level_steps,
            path,
            search_paths,
            root_workflow_id=workflow_id,
            execution=execution,
            presentation=presentation,
        )
        restored_alias_groups = self._alias_group_snapshot_parser.parse(
            raw.get("alias_groups")
        )
        included_steps = self._uses_resolver.resolve(
            inclusion.steps, path, search_paths
        )
        sources = self._source_collector.collect(
            included_steps,
            [source_path, *inclusion.sources],
        )
        mapped_steps = [self._step_mapper.map(step) for step in included_steps]
        script_steps = [
            self._script_file_resolver.resolve(step, path) for step in mapped_steps
        ]
        prompt_steps = [
            self._prompt_resolver.resolve(step, path) for step in script_steps
        ]
        schema_steps = [
            self._schema_resolver.resolve(step, path) for step in prompt_steps
        ]
        step_declarations = [
            self._prompt_annotator.annotate(step) for step in schema_steps
        ]
        normalization = self._metric_normalizer.normalize(
            step_declarations,
            [*inclusion.alias_groups, *restored_alias_groups],
            top_level_step_ids,
        )

        return FlowDef(
            id=workflow_id,
            name=self._config_extractor.extract_name(raw),
            max_turns=self._config_extractor.extract_max_turns(raw),
            steps=[],
            condition=condition,
            execution=inclusion.root_execution or execution,
            presentation=presentation,
            step_declarations=normalization.steps,
            top_level_step_ids=normalization.top_level_step_ids,
            alias_groups=normalization.alias_groups,
            include_chain=inclusion.include_chain,
            source_path=source_path,
            sources=sources,
            workflow_ids=[workflow_id, *inclusion.workflow_ids],
            outputs=self._output_parser.parse(raw.get("outputs"), source_path),
            rule=(
                self._rule_decoder.decode(raw["rule"], "workflow rule declaration")
                if raw.get("rule") is not None
                else None
            ),
        )
