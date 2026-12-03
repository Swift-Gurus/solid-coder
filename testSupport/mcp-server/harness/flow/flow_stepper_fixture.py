"""Provides the run and collaborating spies for one stepper test."""

from dataclasses import dataclass
from unittest.mock import Mock

from harness.flow.flow_stepper import FlowStepper
from harness.models import FlowDef

"""
solid-name: FlowStepperFixture
solid-category: model
solid-spec: [SPEC-027, SPEC-031]
solid-description: Groups a workflow stepper and observable collaborators for turn verification.
"""


@dataclass(frozen=True)
class FlowStepperFixture:
    stepper: FlowStepper
    flow: FlowDef
    submission: Mock
    execution: Mock
