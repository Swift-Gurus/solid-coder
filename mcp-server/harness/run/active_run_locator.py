"""Locates persisted flow runs."""

from __future__ import annotations

from dataclasses import replace

from harness.delegation.linked_run_lookup import LinkedRunLookingUp
from harness.run.active_run_location import ActiveRunLocation
from harness.run.active_run_location_assembling import ActiveRunLocationAssembling
from harness.run.active_run_pointer_storing import ActiveRunPointerStoring
from harness.run.isolated_run_paths import ISOLATED_RUNS_DIRNAME
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: ActiveRunLocator
solid-category: service
solid-spec: [SPEC-031]
solid-description: Resolves locations for the current session's active run and explicitly identified isolated runs.
"""


class ActiveRunLocator:
    def __init__(
        self,
        base_dir_resolver: RunsBaseDirResolving,
        active_run: ActiveRunPointerStoring,
        locations: ActiveRunLocationAssembling,
        linked_runs: LinkedRunLookingUp | None = None,
    ) -> None:
        self._base_dir_resolver = base_dir_resolver
        self._active_run = active_run
        self._locations = locations
        self._linked_runs = linked_runs

    def locate(self, run_id: str | None = None) -> ActiveRunLocation:
        if run_id is None:
            base_dir = self._base_dir_resolver.resolve()
            resolved_run_id = self._active_run.read(base_dir)
            run_dir = base_dir / resolved_run_id
        else:
            root = self._base_dir_resolver.resolve()
            if self._linked_runs is not None:
                linked = self._linked_runs.locate(root, run_id)
                if linked is not None:
                    return replace(
                        self._locations.assemble(run_id, linked.parent, linked),
                        linked=True,
                    )
            isolated_root = root / ISOLATED_RUNS_DIRNAME
            run_dir = isolated_root / run_id
            resolved_run_dir = run_dir.resolve()
            if (
                resolved_run_dir.parent != isolated_root.resolve()
                or not resolved_run_dir.is_dir()
            ):
                raise FileNotFoundError(
                    f"No isolated run found for run_id={run_id}"
                ) from None
            resolved_run_id = run_id
            base_dir = isolated_root
        return self._locations.assemble(resolved_run_id, base_dir, run_dir)
