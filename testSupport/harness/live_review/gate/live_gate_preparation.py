from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing

"""
solid-name: LiveGatePreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Coordinates project, model profile and artifact preparation for a live gate fixture.
"""


class LiveGatePreparation(LiveGatePreparing):
    def __init__(
        self,
        project: LiveGatePreparing,
        profile: LiveGatePreparing,
        artifacts: LiveGatePreparing,
    ) -> None:
        self._project = project
        self._profile = profile
        self._artifacts = artifacts

    def prepare(self) -> None:
        self._project.prepare()
        self._profile.prepare()
        self._artifacts.prepare()
