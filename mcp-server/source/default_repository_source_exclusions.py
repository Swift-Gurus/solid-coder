"""Defines default repository directories excluded from source operations."""

DEFAULT_REPOSITORY_SOURCE_EXCLUDED_DIRECTORIES = frozenset(
    {
        ".build",
        ".claude",
        ".derivedData",
        ".git",
        ".gradle",
        ".idea",
        ".pytest_cache",
        ".solid-coder",
        ".solid_coder",
        "DerivedData",
        "Pods",
        "build",
        "node_modules",
        "references",
        "skills",
        "workflows",
    }
)
