"""Builds local Codex transcript call and response records."""

import json

"""
solid-name: call
solid-category: unit-test
solid-description: Builds a local Codex tool invocation record for protocol verification tests.
"""


def call(call_id: str, code: str) -> str:
    return (
        '{"timestamp":"2026-10-02T00:00:01Z","type":"response_item",'
        '"payload":{"type":"custom_tool_call","name":"exec",'
        f'"call_id":{json.dumps(call_id)},"input":{json.dumps(code)}}}}}'
    )


"""
solid-name: output
solid-category: unit-test
solid-description: Builds a local Codex tool response record for protocol verification tests.
"""


def output(call_id: str, output: str, as_blocks: bool = False) -> str:
    encoded = json.dumps(output)
    content = f'[{{"type":"input_text","text":{encoded}}}]' if as_blocks else encoded
    return (
        '{"timestamp":"2026-10-02T00:00:02Z","type":"response_item",'
        '"payload":{"type":"custom_tool_call_output",'
        f'"call_id":{json.dumps(call_id)},"output":{content}}}}}'
    )
