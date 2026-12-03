from pathlib import Path

"""
solid-name: LinkedProjectConfiguration
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Provides project settings for linked workflow verification.
"""


class LinkedProjectConfiguration:
    def configure(self, project: Path, worker_setting: str | None = None) -> None:
        config = project / ".solid-coder/config.toml"
        config.parent.mkdir(parents=True)
        flags = '[llm]\nbackend = "local"\n[feature_flags]\nflow_plain_text_response = false\n'
        engine = (
            f'[flow_engine]\nparallel_delegate = "{worker_setting}"\n'
            if worker_setting is not None
            else ""
        )
        config.write_text(flags + engine)
