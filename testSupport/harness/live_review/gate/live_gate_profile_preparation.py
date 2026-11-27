import os

from llm_config import LlmConfig

from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing
from testSupport.harness.principle.interfaces import ModelProfileLoading

"""
solid-name: LiveGateProfilePreparation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Loads and validates the explicitly selected model profile once for a fixture.
"""


class LiveGateProfilePreparation(LiveGatePreparing):
    def __init__(self, case, profiles: ModelProfileLoading) -> None:
        self._case = case
        self._profiles = profiles

    def prepare(self) -> None:
        case = self._case
        case.profile = self._profiles.load(case.MODEL_PROFILE)
        case.llm = LlmConfig.model_validate(case.profile.llm)
        if case.llm.backend == "claude":
            case.assertions.assertTrue(
                os.environ.get("ANTHROPIC_API_KEY"),
                "The real Claude write gate requires ANTHROPIC_API_KEY; "
                "otherwise its availability guard bypasses review.",
            )
