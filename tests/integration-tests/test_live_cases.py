"""Single parameterized entry point for explicitly selected live contracts."""

from testSupport.harness.live_selection.runner import run_case


def test_live_case(live_case, live_model_profile, live_execution, live_measurements):
    run_case(live_case, live_model_profile, live_execution)
