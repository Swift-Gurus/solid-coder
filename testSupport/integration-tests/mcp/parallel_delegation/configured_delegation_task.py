"""Defines the model tasks used in configured delegation scenarios."""

"""
solid-name: ConfiguredDelegationTask
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Creates model tasks with a typed readiness response for configured workflow verification.
"""


class ConfiguredDelegationTask:
    def make(self, step_id: str, prompt: str) -> dict:
        return {
            "id": step_id,
            "prompt": prompt,
            "outputs": [
                {"name": "ready", "type": "data", "schema": {"type": "boolean"}}
            ],
        }
