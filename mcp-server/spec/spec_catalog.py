"""
solid-name: SpecCatalog
solid-category: service
solid-description: Discovers specification records and connects their parent and child relationships.
"""

from pathlib import Path

from spec.spec_file_reader import SpecFileReading


class SpecCatalog:
    def __init__(self, reader: SpecFileReading) -> None:
        self._reader = reader

    def load(self, root: Path) -> list[dict]:
        specs = []
        paths = sorted(
            path
            for path in root.rglob("*")
            if self._reader.accepts(path) and path.is_file()
        )
        for path in paths:
            fields = self._reader.read(path)
            if fields.get("number"):
                specs.append(
                    {
                        "number": fields["number"],
                        "feature": fields.get("feature"),
                        "type": fields.get("type"),
                        "status": fields.get("status", "draft"),
                        "parent": fields.get("parent"),
                        "blocked_by": fields.get("blocked-by") or [],
                        "blocking": fields.get("blocking") or [],
                        "path": str(path),
                    }
                )
        return specs

    def add_children(self, specs: list[dict]) -> None:
        by_number = {spec["number"]: spec for spec in specs}
        for spec in specs:
            spec["children"] = []
        for spec in specs:
            parent = by_number.get(spec.get("parent"))
            if parent is not None:
                parent["children"].append(spec["number"])

    def find(self, specs: list[dict], number: str) -> dict | None:
        return next((spec for spec in specs if spec["number"] == number), None)
