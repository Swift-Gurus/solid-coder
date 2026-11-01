"""Carries an existing live contract selected for the shared pytest entry point."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from unittest import TestCase

from testSupport.harness.principle.models import ModelProfile

"""
solid-name: LiveCaseDefinition
solid-category: unit-test
solid-description: Represents selected live test invocation arguments.
"""


@dataclass(frozen=True)
class LiveCaseDefinition:
    id: str
    category: str
    workflow: str | None
    fixture: Path | None
    case_type: type[TestCase] | None = None
    method: str = ""
    arguments: dict = field(default_factory=dict)
    execution: str | None = None
    configuration: dict = field(default_factory=dict)
    setup_fixture: Path | None = None
    case_builder: Callable[["LiveCaseDefinition", ModelProfile], TestCase] | None = None

    def create_case(self, profile: ModelProfile) -> TestCase:
        if self.case_builder is not None:
            return self.case_builder(self, profile)
        case = self.case_type("runTest" if self.arguments else self.method)
        case.MODEL_PROFILE = profile.llm["backend"]
        for name, value in self.configuration.items():
            setattr(case, name, value)
        if self.fixture is not None:
            case.FIXTURE = self.setup_fixture or self.fixture
        if self.arguments:
            case.runTest = partial(getattr(case, self.method), **self.arguments)
        if hasattr(case, "configure_backend"):
            case.configure_backend(profile.llm["backend"])
        if hasattr(case, "TIMEOUT"):
            case.TIMEOUT = profile.llm["timeout"]
        return case
