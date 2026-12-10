"""
solid-name: FlowTransitionGateFactory
solid-category: service
solid-spec: [SPEC-032]
solid-description: Creates instances with all dependencies configured.
solid-tags: [hook]
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[1]
if str(_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_MCP_DIR))

from flow_transition_evaluating import FlowTransitionGate

"""
solid-name: FlowTransitionGateFactory
solid-category: service
solid-spec: [SPEC-032]
solid-description: Provides a ready-to-use flow-transition decision service.
solid-tags: [hook]
"""


class FlowTransitionGateFactory:
    """Factory: wires a FlowTransitionGate against the real filesystem, using production defaults.

    OCP Factory exception: constructing, holding, and wiring concrete dependencies
    is inherently this class's job.
    """

    def __init__(self, base_dir_resolver=None, session_id: str = "") -> None:
        self._base_dir_resolver = base_dir_resolver
        self._session_id = session_id

    def build(self) -> FlowTransitionGate:
        from harness.aggregate.aggregate_ready_step_expander_factory import (
            AggregateReadyStepExpanderFactory,
        )
        from harness.attempt.attempt_exhaustion_evaluator import (
            AttemptExhaustionEvaluator,
        )
        from harness.attempt.attempt_exhaustion_message_builder import (
            AttemptExhaustionMessageBuilder,
        )
        from harness.attempt.attempt_failure_handler import AttemptFailureHandler
        from harness.collection.collection_operation_registrations_factory import (
            CollectionOperationRegistrationsFactory,
        )
        from harness.condition.condition_serializer_factory import (
            make_condition_serializer,
        )
        from harness.delegation.delegation_attempt_state_projector import (
            DelegationAttemptStateProjector,
        )
        from harness.delegation.delegation_driver_store_factory import (
            DelegationDriverStoreFactory,
        )
        from harness.delegation.delegation_journal_factory import (
            DelegationJournalFactory,
        )
        from harness.delegation.delegation_retry_policy import (
            DELEGATION_MAX_ATTEMPTS,
            DelegationRetryPolicy,
        )
        from harness.delegation.delegation_run_paths_factory import (
            DelegationRunPathsFactory,
        )
        from harness.delegation.delegation_state_reader import DelegationStateReader
        from harness.delegation.linked_run_lookup import LinkedRunLookup
        from harness.flow.flow_file_resolver import FlowFileResolver
        from harness.flow.flow_status_reader import FlowStatusReader
        from harness.flow.flow_validation_error_factory import (
            FlowValidationErrorFactory,
        )
        from harness.flow.name_resolving_flow_loader import NameResolvingFlowLoader
        from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
        from harness.include.parallel_group_prerequisite_checker import (
            ParallelGroupPrerequisiteChecker,
        )
        from harness.include.parallel_group_selector import ParallelGroupSelector
        from harness.operation.logical_operation_name_validator import (
            LogicalOperationNameValidator,
        )
        from harness.operation.operation_registry import OperationRegistry
        from harness.path.path_checking import PathChecker
        from harness.project_context import McpRequestContextProjectDirectoryReader
        from harness.rule.rule_execution_instances_resolver_factory import (
            RuleExecutionInstancesResolverFactory,
        )
        from harness.rule.rule_run_finalizer_factory import RuleRunFinalizerFactory
        from harness.run.active_run_location_assembler import ActiveRunLocationAssembler
        from harness.run.active_run_locator import ActiveRunLocator
        from harness.run.active_run_pointer_store import ActiveRunPointerStore
        from harness.run.run_completion_checker import RunCompletionChecker
        from harness.run.run_context_builder import RunContextBuilder
        from harness.run.run_metadata_store import RunMetadataStore
        from harness.run.run_snapshot_resolver import RunSnapshotResolver
        from harness.run.run_timeout_message_builder import RunTimeoutMessageBuilder
        from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
        from harness.session.session_scoped_active_path_resolver import (
            SessionScopedActivePathResolver,
        )
        from harness.session.static_session_id_reader import StaticSessionIdReader
        from harness.step.step_dependency_checker import StepDependencyChecker
        from harness.storage.posix_atomic_file_writer import POSIXAtomicFileWriter
        from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory
        from harness.workflow.workflow_context_values_mapper import (
            WorkflowContextValuesMapper,
        )
        from harness.workflow.workflow_results_context_builder_factory import (
            WorkflowResultsContextBuilderFactory,
        )
        from pending_step_failure_recorder import PendingStepFailureRecorder
        from review.review_operation_registrations_factory import (
            ReviewOperationRegistrationsFactory,
        )
        from review.review_unit_source_identity_resolver_factory import (
            ReviewUnitSourceIdentityResolverFactory,
        )
        from session.project_context import (
            DEFAULT_SESSION_ROOT,
            SessionProjectContextPathResolver,
            SessionProjectDirectoryReader,
        )
        from source.source_operation_registrations_factory import (
            SourceOperationRegistrationsFactory,
        )

        active_run = ActiveRunPointerStore(
            path_resolver=SessionScopedActivePathResolver(
                session_id_reader=StaticSessionIdReader(self._session_id)
            )
        )
        workflow_catalog = WorkflowCatalogFactory().make()
        project_directory = McpRequestContextProjectDirectoryReader(
            session_reader=StaticSessionIdReader(self._session_id),
            session_project_directory=SessionProjectDirectoryReader(
                SessionProjectContextPathResolver(root_directory=DEFAULT_SESSION_ROOT)
            ),
        )
        runs = self._base_dir_resolver or RunsBaseDirResolver()
        journal = DelegationJournalFactory().make()
        delegation_state = DelegationStateReader(
            runs,
            journal.records,
            journal.owner_state,
            DelegationAttemptStateProjector(
                DelegationRetryPolicy(DELEGATION_MAX_ATTEMPTS)
            ),
        )
        run_locator = ActiveRunLocator(
            base_dir_resolver=runs,
            active_run=active_run,
            locations=ActiveRunLocationAssembler(),
            linked_runs=LinkedRunLookup(
                journal.records,
                DelegationRunPathsFactory().make(),
                project_directory,
            ),
        )
        assembly = FlowEngineAssemblyFactory().build(
            workflow_catalog_resolver=workflow_catalog,
            operation_registry=OperationRegistry(
                registrations=[
                    *CollectionOperationRegistrationsFactory().make(),
                    *SourceOperationRegistrationsFactory(
                        project_directory=project_directory,
                    ).make(),
                    *ReviewOperationRegistrationsFactory().make(project_directory),
                ],
                name_validator=LogicalOperationNameValidator(),
                error_factory=FlowValidationErrorFactory(),
            ),
        )
        resolving_flow_loader = NameResolvingFlowLoader(
            file_resolver=FlowFileResolver(
                path_checker=PathChecker(),
                catalog_resolver=workflow_catalog,
            ),
            inner_loader=assembly.flow_loader,
            catalog_scope=workflow_catalog,
        )
        completion_checker = RunCompletionChecker(
            delegations=delegation_state,
            driver_retirement=DelegationDriverStoreFactory().make(
                runs, StaticSessionIdReader(self._session_id)
            ),
            event_appender=assembly.event_appender,
            active_run=active_run,
            exhaustion_evaluator=AttemptExhaustionEvaluator(),
            exhaustion_message_builder=AttemptExhaustionMessageBuilder(),
            timeout_message_builder=RunTimeoutMessageBuilder(),
            finalizer=RuleRunFinalizerFactory(
                RuleExecutionInstancesResolverFactory().make(
                    ReviewUnitSourceIdentityResolverFactory().make()
                )
            ).build(assembly.event_appender),
        )
        attempt_failure_handler = AttemptFailureHandler(
            event_appender=assembly.event_appender,
            event_replayer=assembly.event_replayer,
            completion_checker=completion_checker,
        )
        dependencies = StepDependencyChecker()
        status_reader = FlowStatusReader(
            run_locator=run_locator,
            metadata_store=RunMetadataStore(POSIXAtomicFileWriter()),
            flow_loader=resolving_flow_loader,
            run_snapshot_resolver=RunSnapshotResolver(
                delegations=delegation_state,
                parallel_groups=ParallelGroupSelector(
                    dependencies,
                    ParallelGroupPrerequisiteChecker(dependencies, replace),
                ),
                replace_values=replace,
                event_replayer=assembly.event_replayer,
                context_builder=RunContextBuilder(
                    values_mapper=WorkflowContextValuesMapper()
                ),
                step_resolver=assembly.dynamic_step_resolver,
                results_context_builder=WorkflowResultsContextBuilderFactory().make(
                    assembly.schema_validator
                ),
                dag_runner=assembly.dag_runner,
                aggregate_ready_steps=AggregateReadyStepExpanderFactory().make(
                    assembly.interpolator
                ),
            ),
            condition_serializer=make_condition_serializer(),
            event_replayer=assembly.event_replayer,
        )
        failure_recorder = PendingStepFailureRecorder(
            run_locator=run_locator,
            flow_loader=resolving_flow_loader,
            attempt_failure_handler=attempt_failure_handler,
        )
        return FlowTransitionGate(
            status_reader=status_reader, failure_recorder=failure_recorder
        )
