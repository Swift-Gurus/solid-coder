from typing import Protocol

from harness.models import FlowDef

"""
solid-name: FlowDelegationsReconciling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for settling linked work before the initial workflow snapshot of a request.
"""


class FlowDelegationsReconciling(Protocol):
    def reconcile(self, run_id: str, events_path: str, flow_def: FlowDef) -> None: ...
