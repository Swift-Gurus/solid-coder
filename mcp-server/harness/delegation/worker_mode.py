"""Defines supported worker modes for delegated workflows."""

from enum import Enum

"""
solid-name: WorkerMode
solid-category: model
solid-spec: [SPEC-080]
solid-description: Selects the worker that runs an independent workflow invocation.
"""


class WorkerMode(str, Enum):
    SESSION = "session"
    SUBAGENT = "subagent"
