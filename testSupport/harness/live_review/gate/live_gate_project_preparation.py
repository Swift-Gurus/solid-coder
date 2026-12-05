import shutil

from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateExpectationLoading,
    LiveGateProjectCreating,
)
from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing

"""
solid-name: LiveGateProjectPreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Prepares one complete isolated fixture project with its selected source left unwritten.
"""


class LiveGateProjectPreparation(LiveGatePreparing):
    def __init__(
        self,
        case,
        projects: LiveGateProjectCreating,
        expectations: LiveGateExpectationLoading,
    ) -> None:
        self._case = case
        self._projects = projects
        self._expectations = expectations

    def prepare(self) -> None:
        case = self._case
        case.project = self._projects.create(case.FIXTURE)
        case.assertions.addCleanup(case.project.cleanup)
        if case.FIXTURE is not None and case.FIXTURE.parent.name == case.FIXTURE.stem:
            sources = case.project.root / "Sources"
            shutil.rmtree(sources / "Candidates")
            for name, support in (
                ("shared", case.FIXTURE.parent.parent / "support"),
                ("fixture", case.FIXTURE.parent / "support"),
            ):
                if support.is_dir():
                    shutil.copytree(support, sources / "Support" / name)
        expected = None
        if case.EXPECTATION_PATHS:
            expected = self._expectations.load(case.EXPECTATION_PATHS[0])
        if expected is not None:
            case._expectations = [expected]
            case.EXPECTED_DECISION = expected.decision
            case.EXPECTED_UNIT_NAMES = expected.unit_names
        case.content = case.project.review_target.read_text(encoding="utf-8")
        case.project.review_target.unlink()
        configuration = case.project.root / ".solid-coder" / "config.toml"
        configuration.parent.mkdir()
        parallel = (
            "flow_plain_text_response = false\n"
            "[flow_engine]\n"
            f'parallel_delegate = "{case.PARALLEL_DELEGATE}"\n'
            if case.PARALLEL_DELEGATE
            else ""
        )
        configuration.write_text(
            "code_review_on_write_enabled = true\n"
            f'[feature_flags]\nhealth_check_mode = "{case.HEALTH_CHECK_MODE}"\n'
            f'flow_submission_format = "{case.SUBMISSION_FORMAT}"\n' + parallel,
            encoding="utf-8",
        )
