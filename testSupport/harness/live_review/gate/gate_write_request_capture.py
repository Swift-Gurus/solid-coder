"""Captures write-review requests without running subprocesses."""

import json
from pathlib import Path
from subprocess import CompletedProcess

from source.text_analysis_source import TextAnalysisSource

"""
solid-name: GateWriteRequestCapture
solid-category: unit-test
solid-description: Records source buffers submitted to the write-review boundary.
"""


class GateWriteRequestCapture:
    def __init__(self) -> None:
        self.sources: list[TextAnalysisSource] = []
        self.roots: list[Path] = []
        self.artifacts: list[Path] = []

    def run(self, command: list[str], **kwargs) -> CompletedProcess[str]:
        payload = json.loads(kwargs["input"])
        self.roots.append(Path(kwargs["cwd"]))
        self.artifacts.append(Path(kwargs["stdout"].name).parent)
        self.sources.append(
            TextAnalysisSource(
                virtual_path=payload["tool_input"]["file_path"],
                text=payload["tool_input"]["content"],
            )
        )
        return CompletedProcess(command, 0)
