"""Loads live modules while retaining existing cache identities."""

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from testSupport.harness.live_selection.discovery.module_loading import (
    LiveModuleLoading,
)

"""
solid-name: LiveModuleLoader
solid-category: unit-test
solid-description: Loads live contract definitions from module names or repository files.
"""


class LiveModuleLoader(LiveModuleLoading):
    def __init__(self, root: Path) -> None:
        self._root = root

    def load(self, reference: str) -> ModuleType:
        if not reference.endswith(".py"):
            return importlib.import_module(reference)
        path = self._root / reference
        name = "_selected_live_" + "_".join(
            path.relative_to(self._root).with_suffix("").parts
        ).replace("-", "_")
        if name in sys.modules:
            return sys.modules[name]
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        sys.path.insert(0, str(path.parent))
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path.remove(str(path.parent))
        return module
