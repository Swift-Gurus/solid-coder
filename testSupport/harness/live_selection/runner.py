"""Invokes a selected existing contract through its shared execution harness."""

import unittest
from dataclasses import replace

import pytest

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.principle.models import ModelProfile
from testSupport.harness.profiles.model_profile_environment import (
    model_profile_environment,
)
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader


def run_case(
    definition: LiveCaseDefinition, profile: ModelProfile, execution: str | None
) -> None:
    execution = (
        execution
        or definition.execution
        or definition.configuration.get("EXECUTION_MODE")
    )
    with (
        ModelProfileLoader.use_profile(profile),
        model_profile_environment(profile.profile_path),
    ):
        case = definition.create_case(profile)
        if execution and hasattr(case, "_wrap_scenario"):
            case.EXECUTION_MODE = execution
            original = case._wrap_scenario

            def wrap(scenario):
                if scenario.workflow_id == getattr(case, "REVIEW_WORKFLOW_ID", None):
                    scenario = replace(
                        scenario,
                        workflow_id=getattr(
                            case, "EXECUTION_WORKFLOW_ID", scenario.workflow_id
                        ),
                    )
                wrapped = original(
                    replace(
                        scenario,
                        execution_mode=execution,
                        presentation_mode="combined"
                        if execution == "aggregate"
                        else "individual",
                    )
                )
                if hasattr(case, "REVIEW_WORKFLOW_ID"):
                    case.REVIEW_WORKFLOW_ID = wrapped.workflow_id
                return wrapped

            case._wrap_scenario = wrap
        result = unittest.TestResult()
        unittest.TestSuite([case]).run(result)
        failures = [text for _, text in [*result.failures, *result.errors]]
        if failures or result.unexpectedSuccesses:
            pytest.fail(
                "\n".join(failures) or "Unexpected success in live contract",
                pytrace=False,
            )
        if result.skipped:
            pytest.skip("; ".join(reason for _, reason in result.skipped))
