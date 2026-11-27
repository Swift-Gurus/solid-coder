"""Constructs independent verification roles for continuation guidance."""

from unittest import TestCase

from codex_flow_continuation_instruction_builder import (
    CodexFlowContinuationInstructionBuilder,
)
from flow_recovery_guidance import FlowRecoveryGuidance
from native_flow_continuation_instruction_builder import (
    NativeFlowContinuationInstructionBuilder,
)
from recovering_flow_continuation_instruction_builder import (
    RecoveringFlowContinuationInstructionBuilder,
)

from .assembly_verification import DeferredAssemblyVerification
from .continuation_verification_roles import ContinuationVerificationRoles
from .native_verification import NativeTransportVerification
from .script_recovery_verification import ScriptRecoveryVerification
from .transport_verification import DeferredTransportVerification
from .validation_recovery_verification import ValidationRecoveryVerification

"""
solid-name: ContinuationVerificationFactory
solid-category: factory
solid-description: Constructs independent continuation verification capabilities.
"""


class ContinuationVerificationFactory:
    def make(self, assertions: TestCase) -> ContinuationVerificationRoles:
        recovery = FlowRecoveryGuidance()
        deferred = CodexFlowContinuationInstructionBuilder(recovery=recovery)
        native = RecoveringFlowContinuationInstructionBuilder(
            delegate=NativeFlowContinuationInstructionBuilder(), recovery=recovery
        )
        return ContinuationVerificationRoles(
            deferred_transport=DeferredTransportVerification(deferred, assertions),
            deferred_assembly=DeferredAssemblyVerification(deferred, assertions),
            script_recovery=ScriptRecoveryVerification(deferred, assertions),
            validation_recovery=ValidationRecoveryVerification(deferred, assertions),
            native_transport=NativeTransportVerification(native, assertions),
        )
