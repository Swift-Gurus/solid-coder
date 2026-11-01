"""Projects fields from review evidence."""

from dataclasses import MISSING, dataclass

"""
solid-name: LiveReviewPath
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Represents a review evidence field projection.
"""


@dataclass(frozen=True)
class LiveReviewPath:
    path: str

    def values(self, document: object) -> list:
        values = [document]
        for part in self.path.strip("/").split("/") if self.path.strip("/") else []:
            projected = []
            for value in values:
                if value is MISSING:
                    projected.append(MISSING)
                elif part == "*":
                    projected.extend(
                        value.values() if isinstance(value, dict) else value
                    )
                elif isinstance(value, dict) and part in value:
                    projected.append(value[part])
                elif (
                    isinstance(value, list)
                    and part.isdigit()
                    and int(part) < len(value)
                ):
                    projected.append(value[int(part)])
                else:
                    projected.append(MISSING)
            values = projected
        return values
