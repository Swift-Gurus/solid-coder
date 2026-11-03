"""Reads retained output from captured provider requests."""

from pathlib import Path

from codex_tool_output.captured_run import CapturedCodexTransport
from harness.serialization.json_loading import JsonLoading
from harness.storage.content_hashing import ContentHashing
from serialization.json_serializer import JsonSerializing

"""
solid-name: LoopbackTransportEvidenceReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Reads client tool exposure and retained transport evidence from provider captures.
"""


class LoopbackTransportEvidenceReader:
    def __init__(
        self, loader: JsonLoading, serializer: JsonSerializing, hasher: ContentHashing
    ) -> None:
        self._loader = loader
        self._serializer = serializer
        self._hasher = hasher

    def read(self, artifacts: Path) -> CapturedCodexTransport:
        requests = [
            self._loader.safe_load(path.read_text())
            for path in sorted(artifacts.glob("provider-request-*.json"))
        ]
        if len(requests) != 2:
            raise RuntimeError(
                f"Expected initial and follow-up provider requests; captured {len(requests)}. Diagnostics: {artifacts}"
            )
        definitions = list(requests[0].get("tools", []))
        definitions.extend(
            tool
            for item in requests[0]["input"]
            if item.get("type") == "additional_tools"
            for tool in item["tools"]
        )
        outputs = [
            item["output"]
            for item in requests[1]["input"]
            if item.get("type") in {"function_call_output", "custom_tool_call_output"}
        ]
        if len(outputs) != 1:
            raise RuntimeError(
                f"Expected one captured tool result; got {len(outputs)}. Diagnostics: {artifacts}"
            )
        catalog = self._loader.safe_load(
            (artifacts / "home/models_cache.json").read_text()
        )
        calls = [
            self._loader.safe_load(line)
            for line in (artifacts / "tool-calls.jsonl").read_text().splitlines()
        ]
        return CapturedCodexTransport(
            artifacts,
            definitions,
            self._serializer.serialize(outputs[0]),
            requests,
            calls,
            self._loader.safe_load((artifacts / "command.json").read_text()),
            self._hasher.hash(
                self._serializer.serialize(catalog["models"]).encode("utf-8")
            ),
        )
