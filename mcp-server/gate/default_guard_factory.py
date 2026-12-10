"""Constructs the production write-gate availability guard."""

from config_feature_toggle import ConfigFeatureToggle
from guard_checking import GuardChecking

"""
solid-name: DefaultGuardFactory
solid-category: factory
solid-description: Provides the production write-gate availability guard.
solid-tags: [hook]
"""


class DefaultGuardFactory:
    def create(self) -> GuardChecking:
        import hc_config as health_config

        return ConfigFeatureToggle(
            enabled_fn=lambda: (
                health_config.SolidCoderConfigLoader()
                .load()
                .code_review_on_write_enabled
            ),
        )
