"""Assembles isolated review submission test dependencies."""

import tempfile
import unittest
from pathlib import Path

from pipeline_submission_fixture_factory import PipelineSubmissionFixtureFactory
from submission_context_writer import SubmissionContextWriter
from submission_fixtures import REFS_ROOT

"""
solid-name: SubmissionContextFixture
solid-category: unit-test
solid-description: Provides isolated review submission test dependencies.
"""


class SubmissionContextFixture(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.submitter = PipelineSubmissionFixtureFactory(REFS_ROOT.parent).make
        self.write_context = SubmissionContextWriter().write
