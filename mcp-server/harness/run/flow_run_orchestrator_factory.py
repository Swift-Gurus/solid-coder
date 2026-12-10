"""Composes flow-run orchestration dependencies."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from os import getpid
from pathlib import Path
from time import sleep, time

from harness.aggregate.aggregate_phase_audit import AggregatePhaseAuditEnvelope
from harness.aggregate.aggregate_phase_audit_recorder import AggregatePhaseAuditRecorder
from harness.aggregate.aggregate_ready_step_expander_factory import (
    AggregateReadyStepExpanderFactory,
)
from harness.attempt.attempt_exhaustion_evaluator import AttemptExhaustionEvaluator
from harness.attempt.attempt_exhaustion_message_builder import (
    AttemptExhaustionMessageBuilder,
)
from harness.attempt.attempt_failure_handler import AttemptFailureHandler
from harness.batch.concurrent_session_delegate_batch_runner import (
    ConcurrentSessionDelegateBatchRunner,
)
from harness.collection.collection_operation_registrations_factory import (
    CollectionOperationRegistrationsFactory,
)
from harness.collection.collection_source_reference import CollectionSourceReference
from harness.command.command_allowlist_resolving import CommandAllowlistResolving
from harness.concurrency.executor_item_mapper import ExecutorItemMapper
from harness.concurrency.thread_pool_executor_factory import ThreadPoolExecutorFactory
from harness.condition.condition_serializer_factory import make_condition_serializer
from harness.delegation.assigned_start_call_builder import AssignedStartCallBuilder
from harness.delegation.delegated_child_result_reader import DelegatedChildResultReader
from harness.delegation.delegated_flow_initializer import DelegatedFlowInitializer
from harness.delegation.delegated_rule_result_reader_factory import (
    DelegatedRuleResultReaderFactory,
)
from harness.delegation.delegated_run_provisioner import DelegatedRunProvisioner
from harness.delegation.delegation_ancestry import DelegationAncestry
from harness.delegation.delegation_attempt_policy import DelegationAttemptPolicy
from harness.delegation.delegation_attempt_settlement import DelegationAttemptSettlement
from harness.delegation.delegation_attempt_state_projector import (
    DelegationAttemptStateProjector,
)
from harness.delegation.delegation_audit_projector import DelegationAuditProjector
from harness.delegation.delegation_driver_adoption import DelegationDriverAdoption
from harness.delegation.delegation_driver_store_factory import (
    DelegationDriverStoreFactory,
)
from harness.delegation.delegation_entry_preparer import DelegationEntryPreparer
from harness.delegation.delegation_failure_handler import DelegationFailureHandler
from harness.delegation.delegation_frontier import DelegationFrontier
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.delegation_owner_canceller import DelegationOwnerCanceller
from harness.delegation.delegation_owner_reconciler import DelegationOwnerReconciler
from harness.delegation.delegation_retry_policy import (
    DELEGATION_MAX_ATTEMPTS,
    DelegationRetryPolicy,
)
from harness.delegation.delegation_retry_resumer import DelegationRetryResumer
from harness.delegation.delegation_run_paths_factory import DelegationRunPathsFactory
from harness.delegation.delegation_settlement import DelegationSettlement
from harness.delegation.delegation_state_reader import DelegationStateReader
from harness.delegation.flow_delegation_reconciler import FlowDelegationReconciler
from harness.delegation.linked_run_lookup import LinkedRunLookup
from harness.delegation.parallel_delegation_progress import ParallelDelegationProgress
from harness.delegation.parallel_delegation_waiter import ParallelDelegationWaiter
from harness.delegation.session.detached_session_dispatch_signal import (
    DetachedSessionDispatchSignal,
)
from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawner,
)
from harness.delegation.session.injected_linked_session_runner import (
    InjectedLinkedSessionRunner,
)
from harness.delegation.session.injected_session_dispatch_signal import (
    InjectedSessionDispatchSignal,
)
from harness.delegation.session.injected_session_worker_launcher import (
    InjectedSessionWorkerLauncher,
)
from harness.delegation.session.linked_session_delivery import LinkedSessionDelivery
from harness.delegation.session.linked_session_prompt_builder import (
    LinkedSessionPromptBuilder,
)
from harness.delegation.session.session_capacity_controller import (
    SessionCapacityController,
)
from harness.delegation.session.session_capacity_reader import SessionCapacityReader
from harness.delegation.session.session_lease_store_factory import (
    SessionLeaseStoreFactory,
)
from harness.delegation.session.session_supervisor_loop import SessionSupervisorLoop
from harness.delegation.session.session_work_supervisor_factory import (
    SessionWorkSupervisorFactory,
)
from harness.delegation.session_tracking_delegation_admission import (
    SessionTrackingDelegationAdmission,
)
from harness.delegation.subagent.subagent_dispatch_presenter import (
    SubagentDispatchPresenter,
)
from harness.delegation.subagent.subagent_host_capability import SubagentHostCapability
from harness.delegation.subagent.subagent_launch_failure_recorder import (
    SubagentLaunchFailureRecorder,
)
from harness.delegation.turn_limited_delegation_frontier import (
    TurnLimitedDelegationFrontier,
)
from harness.delegation.worker_mode import WorkerMode
from harness.environment.startup_context_resolver import StartupContextResolver
from harness.execution.delegation_reconciling_execution import (
    DelegationReconcilingExecution,
)
from harness.execution.execution_and_readiness_coordinator import (
    ExecutionAndReadinessCoordinator,
)
from harness.execution.located_delegation_frontier import LocatedDelegationFrontier
from harness.execution.turn_advancer import TurnAdvancer
from harness.flow.flow_file_resolver import FlowFileResolver
from harness.flow.flow_initializer import FlowInitializer
from harness.flow.flow_start_result_builder import FlowStartResultBuilder
from harness.flow.flow_starter import FlowStarter
from harness.flow.flow_status_reader import FlowStatusReader
from harness.flow.flow_stepper_factory import FlowStepperFactory
from harness.flow.flow_submission_format import FlowSubmissionFormat
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.flow.isolated_flow_failure_guard import IsolatedFlowFailureGuard
from harness.flow.name_resolving_flow_loader import NameResolvingFlowLoader
from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
from harness.include.parallel_group_prerequisite_checker import (
    ParallelGroupPrerequisiteChecker,
)
from harness.include.parallel_group_selector import ParallelGroupSelector
from harness.interpolation.interpolation_guard import InterpolationGuard
from harness.metric.metric_derivation_renderer import MetricDerivationRenderer
from harness.operation.logical_operation_name_validator import (
    LogicalOperationNameValidator,
)
from harness.operation.operation_registration import OperationRegistration
from harness.operation.operation_registry import OperationRegistry
from harness.operation.pydantic_operation_invoker import PydanticOperationInvoker
from harness.output.output_recorder import OutputRecorder
from harness.output.output_submission_advancer import OutputSubmissionAdvancer
from harness.path.existing_path_filter import ExistingPathFilter
from harness.path.flow_search_path_resolver import FlowSearchPathResolver
from harness.path.isolated_run_path_resolver import IsolatedRunPathResolver
from harness.path.path_checking import PathChecker
from harness.process.process_execution_factory import ProcessExecutionFactory
from harness.process.process_execution_runner_adapter import (
    ProcessExecutionRunnerAdapter,
)
from harness.project_context import (
    ProjectDirectory,
    ProjectDirectoryReading,
)
from harness.review.review_policy_loader_factory import ReviewPolicyLoaderFactory
from harness.rule.rule_execution_instances_resolver_factory import (
    RuleExecutionInstancesResolverFactory,
)
from harness.rule.rule_run_finalizer_factory import RuleRunFinalizerFactory
from harness.run.active_run_location_assembler import ActiveRunLocationAssembler
from harness.run.active_run_locator import ActiveRunLocator
from harness.run.active_run_lock_clearer import ActiveRunLockClearer
from harness.run.active_run_pointer_store import ActiveRunPointerStore
from harness.run.event_replayer import EventParser
from harness.run.event_run_location_assembler import EventRunLocationAssembler
from harness.run.flow_run_orchestrator import FlowRunOrchestrator
from harness.run.run_completion_checker import RunCompletionChecker
from harness.run.run_context_builder import RunContextBuilder
from harness.run.run_directory_scaffolder import RunDirectoryScaffolder
from harness.run.run_initializer import RunInitializer
from harness.run.run_metadata_store import RunMetadataStore
from harness.run.run_provisioner import RunProvisioner
from harness.run.run_snapshot_resolver import RunSnapshotResolver
from harness.run.run_started_event_recorder import RunStartedEventRecorder
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotator,
)
from harness.run.run_timeout_message_builder import RunTimeoutMessageBuilder
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.script.script_failure_attributor import ScriptFailureAttributor
from harness.script.script_outcome_evaluator import ScriptOutcomeEvaluator
from harness.serialization.json_loading import JsonLoader
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.serialization.pydantic_type_adapter_encoder import (
    PydanticTypeAdapterEncoder,
)
from harness.session.delegate_instruction_builder import DelegateInstructionBuilder
from harness.session.safe_session_delegate_instance_runner import (
    SafeSessionDelegateInstanceRunner,
)
from harness.session.session_delegate_runner import SessionDelegateRunner
from harness.session.session_delegate_running import SessionDelegateRunning
from harness.session.session_id_reading import SessionIdReading
from harness.session.session_scoped_active_path_resolver import (
    SessionScopedActivePathResolver,
)
from harness.session.static_session_id_reader import StaticSessionIdReader
from harness.step.agent_step_handler import AgentStepHandler
from harness.step.authored_instruction_matcher import AuthoredInstructionMatcher
from harness.step.batch_step_output_submission_mapper_factory import (
    BatchStepOutputSubmissionMapperFactory,
)
from harness.step.delegate_step_handler import DelegateStepHandler
from harness.step.engine_step_drainer import EngineStepDrainer
from harness.step.first_ready_step_selector import FirstReadyStepSelector
from harness.step.initial_step_prompt_prefixer import InitialStepPromptPrefixer
from harness.step.operation_step_executor import OperationStepExecutor
from harness.step.operation_step_runner_adapter import OperationStepRunnerAdapter
from harness.step.pass_through_step_submission_validator import (
    PassThroughStepSubmissionValidator,
)
from harness.step.process_step_executor import ProcessStepExecutor
from harness.step.process_step_handler import ProcessStepHandler
from harness.step.ready_step_executor import ReadyStepExecutor
from harness.step.session_delegate_step_batch_runner import (
    SessionDelegateStepBatchRunner,
)
from harness.step.sibling_batch_step_selector_factory import (
    SiblingBatchStepSelectorFactory,
)
from harness.step.single_instance_step_batch_runner import SingleInstanceStepBatchRunner
from harness.step.step_batch_runner_registration import StepBatchRunnerRegistration
from harness.step.step_batch_runner_resolver import StepBatchRunnerResolver
from harness.step.step_dependency_checker import StepDependencyChecker
from harness.step.step_execution_batch_advancer import StepExecutionBatchAdvancer
from harness.step.step_execution_failure_handler import StepExecutionFailureHandler
from harness.step.step_handler_resolver import StepHandlerResolver
from harness.step.step_output_shape_checker import StepOutputShapeChecker
from harness.step.step_output_submission_collector import StepOutputSubmissionCollector
from harness.step.step_output_validator import StepOutputValidator
from harness.step.step_process_execution_resolver import StepProcessExecutionResolver
from harness.step.step_result_builder import StepResultBuilder
from harness.step.step_skip_recorder import StepSkipRecorder
from harness.storage.posix_atomic_file_writer import POSIXAtomicFileWriter
from harness.storage.posix_run_lock import POSIXRunLock
from harness.submissions.flat_submission_recovery import FlatSubmissionRecovery
from harness.submissions.shared_step_instruction_renderer import (
    SharedStepInstructionRenderer,
)
from harness.validation.successful_validation_result_provider import (
    SuccessfulValidationResultProvider,
)
from harness.workflow.plugin_workflow_search_path_resolver import (
    PluginWorkflowSearchPathResolver,
)
from harness.workflow.project_workflow_search_path_resolver import (
    ProjectWorkflowSearchPathResolver,
)
from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory
from harness.workflow.workflow_condition_gate import WorkflowConditionGate
from harness.workflow.workflow_condition_recorder import WorkflowConditionRecorder
from harness.workflow.workflow_context_values_mapper import WorkflowContextValuesMapper
from harness.workflow.workflow_output_value_resolver import WorkflowOutputValueResolver
from harness.workflow.workflow_output_values_resolver import (
    WorkflowOutputValuesResolver,
)
from harness.workflow.workflow_persister_factory import WorkflowPersisterFactory
from harness.workflow.workflow_result_envelope_serializer import (
    WorkflowResultEnvelopeSerializer,
)
from harness.workflow.workflow_results_context_builder_factory import (
    WorkflowResultsContextBuilderFactory,
)
from hooks.support.hook_utils import _resolve_project_root
from mcp_config_builder import McpConfigBuilder
from mcp_config_profile import McpConfigProfile
from process.subprocess.subprocess_adapter import SubprocessAdapter
from pydantic import TypeAdapter
from review.linked_review_prompt_augmenter import LinkedReviewPromptAugmenter
from review.review_unit_source_identity_resolver_factory import (
    ReviewUnitSourceIdentityResolverFactory,
)
from serialization.json_serializer import JsonSerializer
from source.source_search_target import SourceSearchTarget
from utils.prompt_builder import PlainTextFileReader

_DELEGATE_SESSION_TIMEOUT_SECONDS = 300
_DELEGATE_SESSION_MAX_WORKERS = 4


"""
solid-name: FlowRunOrchestratorFactory
solid-category: service
solid-spec: [SPEC-027, SPEC-043]
solid-description: Provides flow-run lifecycle orchestration for executable workflows.
"""


class FlowRunOrchestratorFactory:
    def __init__(
        self,
        base_dir_resolver: RunsBaseDirResolving,
        plugin_root: Path,
        project_directory: ProjectDirectoryReading | None = None,
        command_allowlist_resolver: CommandAllowlistResolving | None = None,
        session_reader: SessionIdReading | None = None,
        session_delegate_runner: SessionDelegateRunning | None = None,
        session_delegate_max_workers: int = _DELEGATE_SESSION_MAX_WORKERS,
        operation_registrations: list[OperationRegistration] | None = None,
        submission_format: FlowSubmissionFormat = FlowSubmissionFormat.NESTED,
        parallel_delegate: Callable[[], WorkerMode] | None = None,
        delegation_clock: Callable[[], float] = time,
        session_capacity_limit: Callable[[], int] | None = None,
        subagent_capabilities: Callable[
            [], SubagentHostCapability
        ] = SubagentHostCapability,
        wait_cancelled: Callable[[float], bool] | None = None,
    ) -> None:
        self._base_dir_resolver = base_dir_resolver
        self._submission_format = submission_format
        self._plugin_root = plugin_root
        self._project_directory = project_directory or ProjectDirectory(
            path=_resolve_project_root()
        )
        self._command_allowlist_resolver = command_allowlist_resolver
        self._session_reader: SessionIdReading = (
            session_reader or StaticSessionIdReader()
        )
        self._session_delegate_runner = session_delegate_runner
        self._session_delegate_max_workers = session_delegate_max_workers
        self._parallel_delegate = parallel_delegate
        self._delegation_clock = delegation_clock
        self._session_capacity_limit = session_capacity_limit
        self._subagent_capabilities = subagent_capabilities
        self._wait_cancelled = wait_cancelled
        self._operation_registrations = operation_registrations or []

    def build(self) -> FlowRunOrchestrator:
        workflow_catalog = WorkflowCatalogFactory().make()
        path_checker = PathChecker()
        error_factory = FlowValidationErrorFactory()
        operation_registry = OperationRegistry(
            registrations=[
                *CollectionOperationRegistrationsFactory().make(),
                *self._operation_registrations,
            ],
            name_validator=LogicalOperationNameValidator(),
            error_factory=error_factory,
        )
        ancestry = DelegationAncestry()
        assembly = FlowEngineAssemblyFactory().build(
            command_allowlist_resolver=self._command_allowlist_resolver,
            workflow_catalog_resolver=workflow_catalog,
            parallel_delegate=self._parallel_delegate,
            delegation_ancestry=ancestry,
            operation_registry=operation_registry,
            template_renderers=[
                renderer
                for registration in self._operation_registrations
                for renderer in registration.template_renderers
            ],
            review_policy_loader=ReviewPolicyLoaderFactory(
                self._project_directory
            ).make(),
        )
        active_run = ActiveRunPointerStore(
            path_resolver=SessionScopedActivePathResolver(
                session_id_reader=self._session_reader
            )
        )
        metadata_store = RunMetadataStore(POSIXAtomicFileWriter())
        journal = DelegationJournalFactory().make(self._delegation_clock)
        delegation_paths = DelegationRunPathsFactory().make()
        run_locks = POSIXRunLock()
        location_assembler = ActiveRunLocationAssembler()
        event_locations = EventRunLocationAssembler(location_assembler)
        parser = EventParser()
        step_result_builder = StepResultBuilder()
        submission_assignments = RunSubmissionAssignmentAnnotator(
            metadata_store,
            FirstReadyStepSelector(),
            SiblingBatchStepSelectorFactory().make(),
            step_result_builder,
        )
        run_locator = ActiveRunLocator(
            base_dir_resolver=self._base_dir_resolver,
            active_run=active_run,
            locations=location_assembler,
            linked_runs=LinkedRunLookup(
                journal.records, delegation_paths, self._project_directory
            ),
        )
        resolving_flow_loader = NameResolvingFlowLoader(
            file_resolver=FlowFileResolver(
                path_checker=path_checker,
                catalog_resolver=workflow_catalog,
            ),
            inner_loader=assembly.flow_loader,
            catalog_scope=workflow_catalog,
        )
        run_context_builder = RunContextBuilder(
            values_mapper=WorkflowContextValuesMapper()
        )
        retry = DelegationRetryPolicy(DELEGATION_MAX_ATTEMPTS)
        retries = DelegationRetryResumer(journal.retries, retry)
        failures = DelegationFailureHandler(journal.failures, retries)
        delegation_state = DelegationStateReader(
            self._base_dir_resolver,
            journal.records,
            journal.owner_state,
            DelegationAttemptStateProjector(retry),
        )
        attempt_policy = DelegationAttemptPolicy(
            self._delegation_clock, _DELEGATE_SESSION_TIMEOUT_SECONDS
        )
        rule_identities = ReviewUnitSourceIdentityResolverFactory().make()
        rule_instances = RuleExecutionInstancesResolverFactory().make(rule_identities)
        rule_finalizer = RuleRunFinalizerFactory(rule_instances)
        settlement = DelegationSettlement(
            root=self._base_dir_resolver,
            project=self._project_directory,
            owners=DelegationOwnerReconciler(
                reader=journal.records,
                expansions=journal.owner_state,
                closures=journal.closures,
                replay=assembly.event_replayer,
                clock=self._delegation_clock,
                timeout=_DELEGATE_SESSION_TIMEOUT_SECONDS * DELEGATION_MAX_ATTEMPTS,
            ),
            attempts=DelegationAttemptSettlement(
                failures=failures,
                retries=retries,
                publication=journal.publication,
                paths=delegation_paths,
                results=DelegatedChildResultReader(
                    replay=assembly.event_replayer,
                    loader=resolving_flow_loader,
                    contexts=run_context_builder,
                    reviews=DelegatedRuleResultReaderFactory().make(
                        rule_identities, rule_instances
                    ),
                    outputs=WorkflowOutputValuesResolver(
                        WorkflowOutputValueResolver(assembly.schema_validator)
                    ),
                ),
                attempts=attempt_policy,
            ),
        )
        reconciliation = FlowDelegationReconciler(settlement)
        driver_store = DelegationDriverStoreFactory().make(
            self._base_dir_resolver, self._session_reader
        )
        driver_adoption = DelegationDriverAdoption(
            self._base_dir_resolver, driver_store, delegation_state
        )
        starts = AssignedStartCallBuilder()
        session_leases = SessionLeaseStoreFactory().make(self._delegation_clock)
        session_capacity = SessionCapacityController(
            self._base_dir_resolver,
            session_leases,
            self._session_capacity_limit
            or (lambda: self._session_delegate_max_workers),
        )
        parked_capacity = SessionCapacityReader(self._base_dir_resolver, session_leases)
        entry_point = (
            Path(__file__).resolve().parents[1]
            / "delegation/session/session_supervisor_process.py"
        )
        if self._session_delegate_runner is None:
            session_dispatch = DetachedSessionDispatchSignal(
                DetachedSessionProcessSpawner(entry_point)
            )
        else:
            delivery = LinkedSessionDelivery(
                session_leases,
                starts,
                LinkedSessionPromptBuilder(),
                InjectedLinkedSessionRunner(self._session_delegate_runner),
                getpid,
            )
            session_dispatch = InjectedSessionDispatchSignal(
                SessionSupervisorLoop(
                    SessionWorkSupervisorFactory().make(
                        work=journal.session_work,
                        records=journal.records,
                        reads=session_leases,
                        writes=session_leases,
                        scheduling=session_leases,
                        launcher=InjectedSessionWorkerLauncher(delivery),
                        settlement=settlement,
                        failures=failures,
                        retry=retry,
                        paths=delegation_paths,
                        clock=self._delegation_clock,
                        live=lambda _pid: True,
                        capacity=self._session_delegate_max_workers,
                    ),
                    sleep,
                )
            )
        step_attempts = AttemptExhaustionEvaluator()
        dependencies = StepDependencyChecker()
        run_snapshot_resolver = RunSnapshotResolver(
            delegations=delegation_state,
            attempts=step_attempts,
            parallel_groups=ParallelGroupSelector(
                dependencies, ParallelGroupPrerequisiteChecker(dependencies, replace)
            ),
            replace_values=replace,
            event_replayer=assembly.event_replayer,
            context_builder=run_context_builder,
            step_resolver=assembly.dynamic_step_resolver,
            results_context_builder=WorkflowResultsContextBuilderFactory().make(
                assembly.schema_validator
            ),
            dag_runner=assembly.dag_runner,
            aggregate_ready_steps=AggregateReadyStepExpanderFactory().make(
                assembly.interpolator, assembly.authored_steps
            ),
        )
        condition_serializer = make_condition_serializer()
        output_recorder = OutputRecorder(
            event_appender=assembly.event_appender,
            derivation_renderer=MetricDerivationRenderer(
                condition_serializer,
                source_encoder=PydanticTypeAdapterEncoder(
                    adapter=TypeAdapter(CollectionSourceReference),
                ),
            ),
        )
        timeout_messages = RunTimeoutMessageBuilder()
        completion_checker = RunCompletionChecker(
            delegations=delegation_state,
            driver_retirement=driver_store,
            event_appender=assembly.event_appender,
            active_run=active_run,
            exhaustion_evaluator=step_attempts,
            exhaustion_message_builder=AttemptExhaustionMessageBuilder(),
            timeout_message_builder=timeout_messages,
            finalizer=rule_finalizer.build(assembly.event_appender),
        )
        attempt_failure_handler = AttemptFailureHandler(
            event_appender=assembly.event_appender,
            event_replayer=assembly.event_replayer,
            completion_checker=completion_checker,
        )
        agent_handler = AgentStepHandler(
            output_validator=StepOutputValidator(
                schema_validator=assembly.schema_validator,
                shape_checker=StepOutputShapeChecker(),
                submission_collector=StepOutputSubmissionCollector(),
            )
        )
        executed_step_validator = PassThroughStepSubmissionValidator(
            SuccessfulValidationResultProvider()
        )
        process_handler = ProcessStepHandler(
            executor=ProcessStepExecutor(
                execution_resolver=StepProcessExecutionResolver(
                    ProcessExecutionFactory(FlowValidationErrorFactory())
                ),
                runner=ProcessExecutionRunnerAdapter(SubprocessAdapter()),
                evaluator=ScriptOutcomeEvaluator(
                    schema_validator=assembly.schema_validator
                ),
            ),
            submission_validator=executed_step_validator,
        )
        operation_handler = ProcessStepHandler(
            executor=OperationStepRunnerAdapter(
                OperationStepExecutor(
                    registry=operation_registry,
                    invoker=PydanticOperationInvoker(error_factory),
                    error_factory=error_factory,
                )
            ),
            submission_validator=executed_step_validator,
        )
        session_delegate_runner = (
            self._session_delegate_runner
            or SessionDelegateRunner(
                mcp_config=McpConfigBuilder(
                    project_root=self._plugin_root,
                    profile=McpConfigProfile.GATE_FLOW,
                    serializer=JsonSerializer(),
                ).build(),
                timeout=_DELEGATE_SESSION_TIMEOUT_SECONDS,
                output_loader=JsonLoader(),
            )
        )
        delegate_handler = DelegateStepHandler(
            agent_handler=agent_handler,
            session_runner=session_delegate_runner,
        )
        step_handler_resolver = StepHandlerResolver(
            handlers={
                "agent": agent_handler,
                "metric": agent_handler,
                "exception": agent_handler,
                "script": process_handler,
                "command": process_handler,
                "delegate": delegate_handler,
                "operation": operation_handler,
            }
        )
        (
            single_agent_batch,
            single_process_batch,
            single_delegate_batch,
            single_operation_batch,
        ) = (
            SingleInstanceStepBatchRunner(handler)
            for handler in (
                agent_handler,
                process_handler,
                delegate_handler,
                operation_handler,
            )
        )
        session_delegate_batch = SessionDelegateStepBatchRunner(
            ConcurrentSessionDelegateBatchRunner(
                item_mapper=ExecutorItemMapper(ThreadPoolExecutorFactory()),
                instance_runner=SafeSessionDelegateInstanceRunner(
                    runner=session_delegate_runner,
                    instruction_builder=DelegateInstructionBuilder(),
                ),
                max_workers=self._session_delegate_max_workers,
            )
        )
        batch_runner_resolver = StepBatchRunnerResolver(
            registrations=[
                StepBatchRunnerRegistration(
                    "delegate", "session", session_delegate_batch
                ),
                StepBatchRunnerRegistration(
                    "delegate", "subagent", single_delegate_batch
                ),
                StepBatchRunnerRegistration("agent", "", single_agent_batch),
                StepBatchRunnerRegistration("metric", "", single_agent_batch),
                StepBatchRunnerRegistration("exception", "", single_agent_batch),
                StepBatchRunnerRegistration("script", "", single_process_batch),
                StepBatchRunnerRegistration("command", "", single_process_batch),
                StepBatchRunnerRegistration("operation", "", single_operation_batch),
            ]
        )
        step_execution_failure_handler = StepExecutionFailureHandler(
            failure_attributor=ScriptFailureAttributor(),
            attempt_failure_handler=attempt_failure_handler,
        )
        step_execution_coordinator = EngineStepDrainer(
            run_snapshot_resolver=run_snapshot_resolver,
            workflow_condition_gate=WorkflowConditionGate(
                context_builder=run_context_builder,
                condition_evaluator=assembly.condition_evaluator,
                decision_recorder=WorkflowConditionRecorder(
                    event_appender=assembly.event_appender,
                    condition_serializer=condition_serializer,
                ),
            ),
            step_skip_recorder=StepSkipRecorder(
                event_appender=assembly.event_appender,
                condition_serializer=condition_serializer,
            ),
            ready_step_executor=ReadyStepExecutor(
                batch_runner_resolver=batch_runner_resolver,
                batch_advancer=StepExecutionBatchAdvancer(
                    validator_resolver=step_handler_resolver,
                    output_recorder=output_recorder,
                    failure_handler=step_execution_failure_handler,
                ),
                output_recorder=output_recorder,
            ),
        )
        interpolation_guard = InterpolationGuard()
        delegation_audit = DelegationAuditProjector(
            delegation_paths,
            assembly.event_appender,
            parser,
            WorkflowResultEnvelopeSerializer(),
        )
        delegation_frontier = DelegationFrontier(
            root=self._base_dir_resolver,
            project=self._project_directory,
            admissions=SessionTrackingDelegationAdmission(
                journal.admission, driver_adoption
            ),
            history=journal.histories,
            subagents=SubagentDispatchPresenter(
                self._subagent_capabilities, journal.offers, starts
            ),
            state=delegation_state,
            is_session_work=lambda record: (
                record.assignment.invocation.worker_mode is WorkerMode.SESSION
            ),
            sessions=session_dispatch,
            locks=run_locks,
            audit=delegation_audit,
        )
        execution_and_readiness_coordinator = ExecutionAndReadinessCoordinator(
            capacity=session_capacity,
            parked=parked_capacity,
            step_execution_coordinator=step_execution_coordinator,
            step_result_builder=step_result_builder,
            interpolation_guard=interpolation_guard,
            run_snapshot_resolver=run_snapshot_resolver,
            completion_checker=completion_checker,
            delegations=LocatedDelegationFrontier(
                event_locations,
                TurnLimitedDelegationFrontier(
                    delegation_frontier,
                    self._base_dir_resolver,
                    journal.closures,
                    delegation_state,
                    timeout_messages,
                ),
            ),
            phase_audit=AggregatePhaseAuditRecorder(
                reader=PlainTextFileReader(),
                parser=EventParser(),
                decoder=PydanticModelDecoder(AggregatePhaseAuditEnvelope),
                appender=assembly.event_appender,
            ),
        )
        startup = StartupContextResolver(
            base_dir_resolver=self._base_dir_resolver,
            search_paths=FlowSearchPathResolver(
                sources=[
                    ProjectWorkflowSearchPathResolver(self._project_directory),
                    PluginWorkflowSearchPathResolver(self._plugin_root),
                ],
                path_filter=ExistingPathFilter(path_checker),
            ),
        )
        scaffolder = RunDirectoryScaffolder(WorkflowPersisterFactory().make())
        started_events = RunStartedEventRecorder(assembly.event_appender)
        linked_initializer = DelegatedFlowInitializer(
            startup=startup,
            project=self._project_directory,
            reader=journal.records,
            transitions=journal.starts,
            paths=delegation_paths,
            locations=location_assembler,
            locks=run_locks,
            provisioner=DelegatedRunProvisioner(
                loader=resolving_flow_loader,
                scaffolder=scaffolder,
                metadata=metadata_store,
                parser=parser,
                start_events=started_events,
                submission_format=self._submission_format,
            ),
            ancestry=ancestry,
            parser=parser,
            errors=error_factory,
        )
        flow_initializer = FlowInitializer(
            startup_context=startup,
            flow_loader=resolving_flow_loader,
            run_provisioner=RunProvisioner(
                run_initializer=RunInitializer(
                    active_run=active_run,
                    scaffolder=scaffolder,
                ),
                metadata_store=metadata_store,
                submission_format=self._submission_format,
            ),
            path_resolver=IsolatedRunPathResolver(),
            location_assembler=location_assembler,
            event_recorder=started_events,
        )
        starter = FlowStarter(
            initializer=flow_initializer,
            linked_initializer=linked_initializer,
            review_prompts=LinkedReviewPromptAugmenter(
                PydanticModelDecoder(SourceSearchTarget),
                InitialStepPromptPrefixer(
                    AuthoredInstructionMatcher(SharedStepInstructionRenderer()),
                    replace,
                ),
            ),
            run_locks=run_locks,
            execution_and_readiness_coordinator=DelegationReconcilingExecution(
                execution_and_readiness_coordinator, reconciliation
            ),
            result_builder=FlowStartResultBuilder(),
            submission_assignments=submission_assignments,
        )
        stepper = FlowStepperFactory().make(
            parallel_waiter=(
                ParallelDelegationWaiter(
                    ParallelDelegationProgress(
                        self._base_dir_resolver,
                        journal.records,
                        journal.owner_state,
                        session_leases,
                        settlement,
                    ),
                    self._wait_cancelled,
                )
                if self._wait_cancelled is not None
                else None
            ),
            native_failures=SubagentLaunchFailureRecorder(
                self._base_dir_resolver,
                self._project_directory,
                journal.records,
                journal.offers,
                error_factory,
            ),
            capacity=session_capacity,
            run_locks=run_locks,
            run_locator=run_locator,
            metadata_store=metadata_store,
            flow_loader=resolving_flow_loader,
            run_snapshot_resolver=run_snapshot_resolver,
            entry=DelegationEntryPreparer(reconciliation, driver_adoption),
            submission_advancer=OutputSubmissionAdvancer(
                step_handler_resolver=step_handler_resolver,
                attempt_failure_handler=attempt_failure_handler,
                session_reader=self._session_reader,
                output_recorder=output_recorder,
                turn_advancer=TurnAdvancer(
                    event_replayer=assembly.event_replayer,
                    event_appender=assembly.event_appender,
                ),
                submission_mapper=BatchStepOutputSubmissionMapperFactory().make(),
            ),
            execution_and_readiness_coordinator=execution_and_readiness_coordinator,
            interpolation_guard=interpolation_guard,
            submission_assignments=submission_assignments,
            submission_recovery=FlatSubmissionRecovery(
                assembly.event_replayer, step_result_builder, completion_checker
            ),
        )
        status_reader = FlowStatusReader(
            run_locator=run_locator,
            metadata_store=metadata_store,
            flow_loader=resolving_flow_loader,
            run_snapshot_resolver=run_snapshot_resolver,
            entry=DelegationEntryPreparer(reconciliation),
            condition_serializer=condition_serializer,
            event_replayer=assembly.event_replayer,
        )
        lock_clearer = ActiveRunLockClearer(
            run_locator=run_locator,
            active_run=active_run,
            cancellation=DelegationOwnerCanceller(
                self._base_dir_resolver,
                delegation_state,
                journal.closures,
                journal.histories,
                self._project_directory,
                run_locks,
                delegation_audit,
                assembly.event_appender,
            ),
        )

        return FlowRunOrchestrator(
            starter=starter,
            stepper=IsolatedFlowFailureGuard(
                stepper=stepper,
                run_locator=run_locator,
                event_replayer=assembly.event_replayer,
                event_appender=assembly.event_appender,
                run_locks=run_locks,
            ),
            status_reader=status_reader,
            lock_clearer=lock_clearer,
            settlement=settlement,
        )
