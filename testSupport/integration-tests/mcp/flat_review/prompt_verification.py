import json
import re
from unittest import TestCase

"""
solid-name: FlatReviewPromptVerification
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Verifies target assignments, task facts and shared output schemas in the real fixture prompt.
"""


class FlatReviewPromptVerification:
    def __init__(self, assertions: TestCase) -> None:
        self._assertions = assertions

    def checklist(self, prompt: str, step: str) -> dict[str, tuple[str, str]]:
        rows = re.findall(
            rf"^- \[ \] (a\d+) · (.*?) · {re.escape(step)}$\n((?:  [^\n]*\n)*)",
            prompt,
            re.MULTILINE,
        )
        targets = {target: (identity, facts) for identity, target, facts in rows}
        self._assertions.assertEqual(len(targets), len(rows))
        self._assertions.assertEqual(
            len({identity for identity, _, _ in rows}), len(rows)
        )
        return targets

    def verify(self, prompt: str, inspection_id: str) -> None:
        assertions = self._assertions
        assertions.assertEqual(prompt.count("\nAssignments:\n"), 1)
        assertions.assertEqual(prompt.count("\nReview checklist:\n"), 1)
        assertions.assertEqual(len(re.findall(r"^Workflow: ", prompt, re.MULTILINE)), 7)
        assignments = prompt.split("\nAssignments:\n", 1)[1].split(
            "\n\nReview checklist:", 1
        )[0]
        rows = [line.strip() for line in assignments.splitlines() if line.strip()]
        assertions.assertEqual(len(rows), 4)
        assertions.assertEqual(
            {row.split(":", 1)[0] for row in rows},
            {
                "ReviewTarget.swift",
                "CatalogOperations",
                "CatalogService",
                "CatalogReader",
            },
        )
        items = re.findall(r"^- \[ \] (a\d+) · (.*?) · (\S+)$", prompt, re.MULTILINE)
        assertions.assertEqual(len(items), 30)
        assertions.assertEqual(len({item[0] for item in items}), 30)
        assertions.assertIn(
            (inspection_id, "CatalogService", "lsp/classify_type_inspections"), items
        )
        inspection = prompt.split(f"- [ ] {inspection_id} ·", 1)[1].split("- [ ] ", 1)[
            0
        ]
        assertions.assertIn("store as? MemoryCatalogStore", inspection)
        assertions.assertIn(
            "Value: developer; Contract: developer; Destination: developer", inspection
        )
        schema_offset = prompt.index(
            "{", prompt.index("Call flow_next with outputs matching this schema.")
        )
        schema = json.loads(prompt[schema_offset:])
        assertions.assertEqual(set(schema["properties"]), {"submissions"})
        contracts = schema["$defs"]
        assertions.assertEqual(len(contracts), 11)
        assertions.assertEqual(
            len(
                {
                    json.dumps(contract, sort_keys=True)
                    for contract in contracts.values()
                }
            ),
            11,
        )
