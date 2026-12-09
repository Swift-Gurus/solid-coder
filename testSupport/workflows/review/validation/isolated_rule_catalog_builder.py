"""Builds an isolated plugin catalog that contains a single bundled rule."""

import shutil
import textwrap
from pathlib import Path

"""
solid-name: IsolatedRuleCatalogBuilder
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Copies one bundled rule into a temporary plugin catalog and writes a bundle workflow that includes every rule in it.
"""


class IsolatedRuleCatalogBuilder:
    def __init__(self, source_plugin_root: Path, rule_id: str) -> None:
        self._source_plugin_root = source_plugin_root
        self._rule_id = rule_id

    def build(self, plugin_root: Path) -> Path:
        rule_package = plugin_root / "workflows" / "review" / "rules" / self._rule_id
        shutil.copytree(
            self._source_plugin_root / "workflows" / "review" / "rules" / self._rule_id,
            rule_package,
        )
        bundle = (
            plugin_root / "workflows" / "review" / "bundles" / f"{self._rule_id}-skip"
        )
        bundle.mkdir(parents=True)
        workflow_path = bundle / "workflow.yaml"
        workflow_path.write_text(
            textwrap.dedent(
                f"""
                id: {self._rule_id}-skip-test
                name: Skip Test
                max_turns: 5
                steps:
                  - include:
                      rules: all
                    as: rule_reviews
                    with:
                      review_unit: "{{{{params.review_unit}}}}"
                """
            ),
            encoding="utf-8",
        )
        return workflow_path
