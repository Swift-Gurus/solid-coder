"""Prepared local-provider inputs for the production child contract."""

from dataclasses import dataclass
from pathlib import Path

from production_child.case import ProductionStopCase
from production_child.offline_preparation import OfflineStopPreparation

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: OfflineStopCase
solid-category: unit-test
solid-description: Describes credential-free production-child stopping scenarios.
"""


@dataclass(frozen=True)
class OfflineStopCase:
    case: ProductionStopCase
    request: LiveSessionRequest
    preparation: OfflineStopPreparation
    provider_artifacts: Path
