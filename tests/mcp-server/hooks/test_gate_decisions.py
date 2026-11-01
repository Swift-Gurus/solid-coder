"""Verifies review-only authorization for prospective source writes."""

from pathlib import Path
from unittest.mock import patch

import pytest
from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

import pre_write_gate
import test_utils
from health_check_outcome import HealthCheckOutcome
from hooks._gate_fixtures import (
    FM,
    HC,
    LONG_SWIFT,
    LONG_SWIFT_WITH_FRONTMATTER,
    SHORT_SWIFT,
    VIOLATIONS,
    call_main,
    event,
)
from solid_coder_config import SolidCoderConfig
from test_utils import parse_hook_output


@pytest.fixture(autouse=True)
def enabled_write_review():
    with patch(
        "hc_config.SolidCoderConfigLoader.load",
        return_value=SolidCoderConfig(code_review_on_write_enabled=True),
    ):
        yield


@pytest.mark.parametrize("tool_name", ["Write", "Edit"])
@pytest.mark.parametrize("content", [SHORT_SWIFT, LONG_SWIFT_WITH_FRONTMATTER])
def test_clean_review_allows_original_input_without_correction(tool_name, content):
    tool_event = event(tool_name, "/src/Foo.swift", content)
    original_input = dict(tool_event["tool_input"])
    with (
        patch(FM) as correction,
        patch(HC, return_value=HealthCheckOutcome()) as review,
    ):
        code, output = call_main(tool_event)

    review.assert_called_once()
    assert review.call_args.args[0] == content
    correction.assert_not_called()
    assert code == 0
    assert output == ""
    assert tool_event["tool_input"] == original_input


def test_review_violations_block_without_correction():
    with (
        patch(FM) as correction,
        patch(HC, return_value=HealthCheckOutcome(violations=VIOLATIONS)),
    ):
        _, output = call_main(
            event("Write", "/src/Foo.swift", LONG_SWIFT_WITH_FRONTMATTER)
        )

    decision = parse_hook_output(output)
    assert decision["permissionDecision"] == "deny"
    assert "SRP" in decision["permissionDecisionReason"]
    assert "The file was NOT written" in decision["permissionDecisionReason"]
    assert "updatedInput" not in decision
    correction.assert_not_called()


def test_review_error_blocks_without_correction():
    with (
        patch(FM) as correction,
        patch(HC, side_effect=RuntimeError("Health checker returned no result")),
    ):
        code, output = call_main(event("Write", "/src/Foo.swift", LONG_SWIFT))

    assert code == 0
    decision = parse_hook_output(output)
    assert decision["permissionDecision"] == "deny"
    assert "Health checker returned no result" in decision["permissionDecisionReason"]
    correction.assert_not_called()


def test_malformed_stdin_allows():
    code, _ = test_utils.call_main_with_invalid_stdin(pre_write_gate.main)
    assert code == 0
