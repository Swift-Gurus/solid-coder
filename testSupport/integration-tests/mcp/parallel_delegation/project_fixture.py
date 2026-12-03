"""Stages the same review package for inline and delegated execution."""

import json
import shutil
from pathlib import Path

import yaml
from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.rule_catalog_fixture import DelegationRuleCatalogFixture

_FIXTURE = Path(__file__).parent / "fixtures" / "fixture-1"


class DelegationProjectFixture:
    def __init__(
        self,
        root: Path,
        mode: str | None,
        *,
        parallel_group: bool = False,
        batch: bool = False,
        batch_label: str = "{{item.symbol}}",
        nested: bool = False,
        catalog: bool = False,
    ) -> None:
        self.root = root
        self.prepared = json.loads((_FIXTURE / "prepared.json").read_text())
        self.units = [unit for unit in self.prepared["units"] if unit["enabled"]]
        self.runs = solid_coder_project_dir(root) / "runs" / "subagents"
        workflows = root / "workflows"
        shutil.copytree(_FIXTURE / "rule", workflows / "rule")
        if nested:
            shutil.copytree(_FIXTURE / "outer", workflows / "outer")
        parent = yaml.safe_load((_FIXTURE / "parent" / "workflow.yaml").read_text())
        include = parent["steps"][1]
        if catalog:
            DelegationRuleCatalogFixture(
                _FIXTURE / "catalog" / "workflow.yaml", workflows
            ).stage()
            self.units = self.units[:2]
            self.prepared["units"] = self.units
            include["include"] = {"rules": "all"}
            del include["when"]
        if mode is not None:
            include["delegate"] = mode
        if batch:
            include["for_each"] = {
                "source": include["for_each"],
                "mode": "batch",
                "label": batch_label,
            }
        if parallel_group:
            parent["steps"][1] = {
                "group": "rule_reviews",
                "execution": {"mode": "parallel"},
                "steps": [include],
            }
        if parallel_group or catalog:
            parent["steps"].pop()
        parent_path = workflows / "parent" / "workflow.yaml"
        parent_path.parent.mkdir()
        parent_path.write_text(yaml.safe_dump(parent, sort_keys=False))
        (root / "Target.swift").write_text("struct OnDiskOnly {}\n")

    def audit_directory(self, parent_id: str, delegation_id: str) -> Path:
        return self.runs / parent_id / "logs" / "delegate" / delegation_id
