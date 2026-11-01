"""Checks unavailable metadata and preservation of declared restrictions."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from health.llama.timer import TimeMeasuring
from process.subprocess.subprocess_error import SubprocessError
from process.subprocess.subprocess_json_running import SubprocessJsonRunning
from source.analysis.provenance.native.module_context.swift_package_description import (
    SwiftPackageDescription,
)
from source.analysis.provenance.native.module_context.swift_package_manifest import (
    SwiftPackageManifest,
)
from source.analysis.provenance.native.module_context.swift_package_metadata_parser import (
    SwiftPackageMetadataParser,
)

"""
solid-name: TestSwiftPackageMetadataParser
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies typed package metadata and unavailable metadata reporting.
"""


class TestSwiftPackageMetadataParser(TestCase):
    def setUp(self):
        self.runner = Mock(spec=SubprocessJsonRunning)
        self.timer = Mock(spec=TimeMeasuring)
        self.timer.now.return_value = 0
        self.parser = SwiftPackageMetadataParser(
            command=["swift"],
            runner=self.runner,
            descriptions=PydanticModelDecoder(SwiftPackageDescription),
            manifests=PydanticModelDecoder(SwiftPackageManifest),
            timer=self.timer,
        )

    def test_description_failure_is_reported_as_unavailable(self):
        self.runner.run.side_effect = SubprocessError("manifest cannot be evaluated")
        with self.assertRaisesRegex(ValueError, "metadata is unavailable"):
            self.parser.parse(Path("/project"))

    def test_manifest_failure_is_reported_as_unavailable(self):
        self.runner.run.side_effect = [
            {"path": "/project", "targets": []},
            SubprocessError("dump-package failed"),
        ]
        with self.assertRaisesRegex(ValueError, "metadata is unavailable"):
            self.parser.parse(Path("/project"))

    def test_plugin_restriction_survives_metadata_decoding(self):
        plugins = [{"plugin": ["Generator", None]}]
        self.runner.run.side_effect = [
            {"path": "/project", "targets": []},
            {
                "targets": [
                    {
                        "name": "Fixture",
                        "type": "regular",
                        "pluginUsages": plugins,
                    }
                ]
            },
        ]
        _, manifest = self.parser.parse(Path("/project"))
        self.assertEqual(manifest.targets[0].plugins, plugins)
