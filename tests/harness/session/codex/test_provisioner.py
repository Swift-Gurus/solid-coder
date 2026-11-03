"""Verifies isolated plugin trust and provisioning diagnostics."""

import json
from subprocess import CompletedProcess

from testSupport.harness.session.codex.provisioning_fixture import (
    CodexProvisioningFixture,
)

"""
solid-name: TestCodexSessionProvisioner
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies isolated plugin trust rejects unverified configuration and retains diagnostics.
"""


class TestCodexSessionProvisioner(CodexProvisioningFixture):
    def test_install_trusts_only_the_matching_copied_mise_config(self) -> None:
        self.provisioner.install(self.request, self.environment, self.root)
        self.assertEqual(self.process.call_count, 2)
        self.assertEqual(
            self.process.call_args.args[0], ["mise", "trust", str(self.config)]
        )
        self.assertEqual(self.process.call_args.kwargs["env"], self.environment)
        self.assertEqual(
            (self.root / "mise-trust.stdout.log").read_text(), self.trust.stdout
        )
        self.assertEqual(
            (self.root / "mise-trust.stderr.log").read_text(), self.trust.stderr
        )

    def test_install_rejects_mise_config_outside_the_isolated_plugin_cache(
        self,
    ) -> None:
        self.process.side_effect = None
        self.process.return_value = CompletedProcess(
            [], 0, json.dumps({"installedPath": str(self.request.plugin_root)}), ""
        )
        with self.assertRaisesRegex(RuntimeError, "outside the isolated plugin cache"):
            self.provisioner.install(self.request, self.environment, self.root)
        self.assertEqual(self.process.call_count, 1)

    def test_install_rejects_changed_or_escaping_copied_mise_config(self) -> None:
        self.process.side_effect = None
        self.process.return_value = self.install
        self.config.write_text('[tools]\npython = "3.14"\n')
        with self.assertRaisesRegex(RuntimeError, "does not match the checkout"):
            self.provisioner.install(self.request, self.environment, self.root)
        self.config.unlink()
        self.config.symlink_to(self.source)
        with self.assertRaisesRegex(RuntimeError, "outside the installed plugin"):
            self.provisioner.install(self.request, self.environment, self.root)
        self.assertEqual(self.process.call_count, 2)

    def test_install_preserves_failed_mise_trust_diagnostics(self) -> None:
        trust = CompletedProcess([], 1, "partial diagnostic", "permission denied")
        self.process.side_effect = [self.install, trust]
        with self.assertRaisesRegex(RuntimeError, "permission denied"):
            self.provisioner.install(self.request, self.environment, self.root)
        self.assertEqual(
            (self.root / "mise-trust.stdout.log").read_text(), trust.stdout
        )
        self.assertEqual(
            (self.root / "mise-trust.stderr.log").read_text(), trust.stderr
        )
