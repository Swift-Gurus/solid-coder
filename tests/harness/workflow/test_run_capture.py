"""Exercises canonical workflow capture using persisted offline evidence."""

import pytest

pytest_plugins = ["testSupport.harness.workflow.run_capture_fixture"]


def test_new_child_run_is_preserved_completely(workflow_capture):
    capture, session, runs = workflow_capture

    preserved = capture.capture(session, {runs / "previous" / "events.jsonl"})

    assert preserved.session is session
    assert (preserved.run_directory / "events.jsonl").read_bytes() == (
        runs / "child" / "events.jsonl"
    ).read_bytes()
    assert (preserved.run_directory / "nested" / "state.bin").read_bytes() == (
        runs / "child" / "nested" / "state.bin"
    ).read_bytes()


def test_corrupt_event_log_is_rejected_and_retained(workflow_capture):
    capture, session, runs = workflow_capture
    source = runs / "child" / "events.jsonl"
    source.write_text(source.read_text() + "invalid-json\n")

    with pytest.raises(ValueError, match="Incomplete parsing"):
        capture.capture(session, {runs / "previous" / "events.jsonl"})

    assert (
        session.artifact_directory / "flow-run" / "events.jsonl"
    ).read_bytes() == source.read_bytes()


def test_another_sessions_events_cannot_pass_ownership(workflow_capture):
    capture, session, runs = workflow_capture
    source = runs / "child" / "events.jsonl"
    source.write_text(source.read_text().replace('"child"', '"different-child"'))

    with pytest.raises(AssertionError, match="different-child"):
        capture.capture(session, {runs / "previous" / "events.jsonl"})
