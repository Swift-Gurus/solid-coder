"""
solid-name: SpecWorkspace
solid-category: boundary-adapter
solid-description: Locates a specification tree and retrieves its effective naming settings.
"""

from pathlib import Path

from health.config.optional_config_section_reading import OptionalConfigSectionReading
from health.config.specs_config import SpecsConfig
from scoring.parent_chain import parent_chain

from spec.spec_naming import SpecNaming


class SpecWorkspace:
    def __init__(
        self, directory: Path, read_section: OptionalConfigSectionReading
    ) -> None:
        self._directory = directory
        self._read_section = read_section

    def root(self, override: str | None, *, spec_file: Path | None = None) -> Path:
        if override:
            return (self._directory / override).resolve()
        if spec_file is not None:
            for ancestor in spec_file.absolute().parents:
                if ancestor.name == "specs" and ancestor.parent.name in (
                    ".agents",
                    ".claude",
                ):
                    return ancestor.resolve()
        for directory in parent_chain(self._directory):
            specs = directory / ".claude" / "specs"
            if specs.is_dir():
                return specs
        for directory in parent_chain(self._directory):
            specs = directory / ".agents" / "specs"
            if specs.is_dir() and self._settings_for(specs) is not None:
                return specs
        return self._directory / ".claude" / "specs"

    def naming_for(self, directory: Path) -> SpecNaming:
        settings = self._settings_for(directory)
        return SpecNaming(
            SpecsConfig.model_validate(settings) if settings is not None else None
        )

    def _settings_for(self, directory: Path) -> dict | None:
        return self._read_section(
            "specs", _cwd=directory, _fallback_cwd=self._directory
        )
