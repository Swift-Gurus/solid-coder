"""Applies configured model and worker settings to an isolated delegation project."""

import json
from pathlib import Path

from testSupport.harness.principle.models import ModelProfile

"""
solid-name: ConfiguredDelegationProjectSettings
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Configures the chosen model and worker capacity for a delegated acceptance run.
"""


class ConfiguredDelegationProjectSettings:
    def write(self, project: Path, profile: ModelProfile) -> None:
        config = project / ".solid-coder/config.toml"
        llm = profile.llm
        config.write_text(
            "[llm]\n"
            f"backend = {json.dumps(llm['backend'])}\n"
            f"model = {json.dumps(llm['model'])}\n"
            f"timeout = {min(llm['timeout'], 120)}\n"
            '[flow_engine]\nmax_parallel_sessions = 2\npermitted_executables = ["python3"]\n'
            "[feature_flags]\nflow_plain_text_response = false\n"
        )
