"""Carries independent continuation verification capabilities."""

from dataclasses import dataclass

from .continuation_guidance_verifying import ContinuationGuidanceVerifying

"""
solid-name: ContinuationVerificationRoles
solid-category: model
solid-description: Carries independent continuation verification capabilities.
"""


@dataclass(frozen=True)
class ContinuationVerificationRoles:
    deferred_transport: ContinuationGuidanceVerifying
    deferred_assembly: ContinuationGuidanceVerifying
    script_recovery: ContinuationGuidanceVerifying
    validation_recovery: ContinuationGuidanceVerifying
    native_transport: ContinuationGuidanceVerifying
