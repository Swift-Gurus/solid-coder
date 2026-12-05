"""Checks completion-driven instructions at the public workflow MCP boundary."""

import pytest
from parallel_delegation.initial_native_frontier_fixture_factory import (
    InitialNativeFrontierFixtureFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestParallelWaitRendering
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies that parallel native offers advertise completion waiting in both public response formats.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestParallelWaitRendering:
    @pytest.mark.parametrize(
        ("plain", "expected_instruction", "old_instruction"),
        [
            (True, "terminal worker notification", "after 1 seconds"),
            (False, "wait_for_native_completion", "retry_after_seconds"),
        ],
        ids=["text", "json"],
    )
    def test_parallel_offer_explains_completion_instead_of_polling(
        self, tmp_path, plain, expected_instruction, old_instruction
    ):
        fixture = InitialNativeFrontierFixtureFactory().make(
            tmp_path / "project", plain=plain, parallel=True
        )

        instruction = fixture.start()

        assert expected_instruction in instruction
        assert old_instruction not in instruction
