"""Extracts and reconciles command-line spellings of a spec tree override."""

from pathlib import Path
from typing import Protocol

_ROOT_FLAGS = ("--specs-root", "--root-folder")

"""
solid-name: SpecRootArgumentsExtracting
solid-category: abstraction
solid-description: Contract for extracting a validated spec root from command arguments.
"""


class SpecRootArgumentsExtracting(Protocol):
    def extract(
        self, arguments: list[str], *, preferred: str | None = None
    ) -> tuple[str | None, list[str]]: ...


"""
solid-name: SpecRootArguments
solid-category: boundary-adapter
solid-description: Reconciles aliases for an explicit spec tree while preserving other arguments.
"""


class SpecRootArguments(SpecRootArgumentsExtracting):
    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def extract(
        self, arguments: list[str], *, preferred: str | None = None
    ) -> tuple[str | None, list[str]]:
        remainder: list[str] = []
        roots: dict[str, str] = {}
        index = 0
        while index < len(arguments):
            token = arguments[index]
            flag, separator, value = token.partition("=")
            flag = flag.replace("_", "-")
            index += 1
            if flag not in _ROOT_FLAGS:
                remainder.append(token)
                continue
            if (
                not separator
                and index < len(arguments)
                and not arguments[index].startswith("--")
            ):
                value = arguments[index]
                index += 1
            root = self._resolve(value, flag)
            if flag in roots and roots[flag] != root:
                raise ValueError(f"Conflicting spec root overrides for {flag}")
            roots[flag] = root

        canonical = roots.get("--specs-root")
        alias = roots.get("--root-folder")
        preferred_root = (
            self._resolve(preferred, "--specs-root") if preferred is not None else None
        )
        if alias is not None and any(
            path is not None and path != alias for path in (canonical, preferred_root)
        ):
            raise ValueError(
                "Conflicting spec root overrides: --specs-root and --root-folder"
            )
        # Preserve the MCP field's precedence over its historical flag in args.
        return preferred_root or canonical or alias, remainder

    def _resolve(self, value: str, flag: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{flag} requires a path")
        try:
            return str((self._directory / value).resolve())
        except (OSError, RuntimeError, ValueError) as error:
            raise ValueError(f"Invalid path for {flag}: {error}") from error
