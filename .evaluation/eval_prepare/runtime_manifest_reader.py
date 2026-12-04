"""Reads repository-relative paths from a runtime.txt manifest."""

from pathlib import Path


class RuntimeManifestReader:
    def read(self, manifest: Path) -> list[str]:
        entries = (
            line.split("#", 1)[0].strip() for line in manifest.read_text().splitlines()
        )
        return [entry for entry in entries if entry]
