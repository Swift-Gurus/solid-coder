"""Combines the context roles required by the shared live-test facade."""

from typing import Protocol

from testSupport.harness.session.context.backend_selecting import LiveBackendSelecting
from testSupport.harness.session.context.flow_instruction_formatting import (
    FlowInstructionFormatting,
)
from testSupport.harness.session.context.parent_session_reading import (
    ParentSessionReading,
)

"""
solid-name: LiveTestContextReading
solid-category: abstraction
solid-spec: [SPEC-077]
solid-description: Contract for the combined context roles required by the shared live-test facade.
"""


class LiveTestContextReading(
    ParentSessionReading, FlowInstructionFormatting, LiveBackendSelecting, Protocol
):
    pass
