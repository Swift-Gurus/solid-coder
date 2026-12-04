"""
solid-name: SpecWorkspace
solid-category: boundary-adapter
solid-description: Locates a specification tree and retrieves its effective naming settings.
"""

from pathlib import Path

from health.config.hc_config_core import find_repository_root
from health.config.optional_config_section_reading import OptionalConfigSectionReading
from health.config.specs_config import SpecsConfig
from scoring.parent_chain import parent_chain

from spec.spec_naming import SpecNaming
from spec.spec_root_selection import SpecRootSelection


class SpecWorkspace:
    def __init__(
        self, directory: Path, read_section: OptionalConfigSectionReading
    ) -> None:
        self._directory = directory
        self._read_section = read_section

    def root(
        self, override: str | None, *, spec_file: Path | None = None
    ) -> SpecRootSelection:
        directory = self._directory.resolve()
        if override is not None:
            if not isinstance(override, str) or not override.strip():
                raise ValueError("A spec root override requires a non-empty path")
            return SpecRootSelection((directory / override).resolve(), requested=True)

        repository = find_repository_root(directory)
        settings = self._settings_for(directory)
        if settings and (configured := settings.get("root")):
            base = repository or directory
            return SpecRootSelection((base / configured).resolve(), requested=True)

        if spec_file is not None:
            for ancestor in spec_file.absolute().parents:
                if ancestor.name == "specs" and ancestor.parent.name in (
                    ".agents",
                    ".claude",
                ):
                    return SpecRootSelection(ancestor.resolve(), requested=False)
        return SpecRootSelection(
            self._conventional_root(directory, repository), requested=False
        )

    def _conventional_root(self, directory: Path, repository: Path | None) -> Path:
        if (
            repository is not None
            and (existing := self._existing_root((repository,))) is not None
        ):
            return existing
        directories = tuple(
            ancestor
            for ancestor in parent_chain(directory)
            if repository is None
            or (ancestor != repository and ancestor.is_relative_to(repository))
        )
        return (
            self._existing_root(directories)
            or ((repository or directory) / ".claude" / "specs").resolve()
        )

    def _existing_root(self, directories: tuple[Path, ...]) -> Path | None:
        for ancestor in directories:
            specs = ancestor / ".claude" / "specs"
            if specs.is_dir():
                return specs.resolve()
        for ancestor in directories:
            specs = ancestor / ".agents" / "specs"
            if specs.is_dir() and self._settings_for(specs) is not None:
                return specs.resolve()
        return None

    def naming_for(self, directory: Path) -> SpecNaming:
        settings = self._settings_for(directory)
        return SpecNaming(
            SpecsConfig.model_validate(settings) if settings is not None else None
        )

    def _settings_for(self, directory: Path) -> dict | None:
        return self._read_section(
            "specs", _cwd=directory, _fallback_cwd=self._directory
        )
