"""Groups the process controls for detached linked-session cases."""

from dataclasses import dataclass

from parallel_delegation.detached_supervisor_control import DetachedSupervisorControl
from parallel_delegation.detached_worker_control import DetachedWorkerControl
from parallel_delegation.detached_worker_progress import DetachedWorkerProgress
from parallel_delegation.linked_delegation_case import LinkedDelegationCase
from parallel_delegation.linked_flow_connection import LinkedFlowConnection

"""
solid-name: DetachedSessionFixture
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Groups the workflow, worker signals, and supervisor controls used to verify detached sessions.
"""


@dataclass(frozen=True)
class DetachedSessionFixture:
    case: LinkedDelegationCase
    workers: DetachedWorkerControl
    progress: DetachedWorkerProgress
    supervisor: DetachedSupervisorControl

    def submit_preparation(
        self, connection: LinkedFlowConnection, request_id: int
    ) -> str:
        started = self.case.parent.call(
            "flow_start", {"flow": "acceptance-review-parent", "isolated": True}
        )
        owner = started["run_id"]
        connection.send_tool(
            request_id,
            "flow_next",
            {"run_id": owner, "outputs": {"prepare-1": self.case.project.prepared}},
        )
        return owner
