"""Writes the existing classification input into a staged flow fixture."""

from pathlib import Path

"""
solid-name: FlowClassificationPromptWriter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Writes classification inputs into staged flow routing fixtures.
"""


class FlowClassificationPromptWriter:
    def write(
        self,
        workflow_package: Path,
        classification_text: str,
    ) -> None:
        prompt = (
            "Classify the text below as exactly `question` or `statement`.\n\n"
            "Use `question` when the text asks for information. Use `statement` "
            "when it asserts information without asking for an answer.\n\n"
            "Submit only the selected value as the `category` output field.\n\n"
            f"Text:\n{classification_text}\n"
        )
        (workflow_package / "prompts" / "classify.md").write_text(
            prompt,
            encoding="utf-8",
        )
