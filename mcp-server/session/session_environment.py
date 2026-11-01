"""Scopes managed-session identity changes to a nested invocation."""

from collections.abc import Iterator, MutableMapping
from contextlib import contextmanager


# solid-name: preserve_session_type
# solid-category: utility
# solid-description: Restores the caller's session type after a nested managed session.
# solid-tags: [hook]
@contextmanager
def preserve_session_type(environment: MutableMapping[str, str]) -> Iterator[None]:
    previous = environment.get("SOLID_CODER_SESSION_TYPE")
    try:
        yield
    finally:
        if previous is None:
            environment.pop("SOLID_CODER_SESSION_TYPE", None)
        else:
            environment["SOLID_CODER_SESSION_TYPE"] = previous
