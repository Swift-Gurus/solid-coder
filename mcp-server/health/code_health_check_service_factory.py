"""Assembles prospective health checking with scoped session identity."""

import os
from collections.abc import Callable
from functools import partial
from pathlib import Path

from code_health_check_request_checking import CodeHealthCheckRequestChecking
from code_health_check_service import CodeHealthCheckService
from health_check_outcome import HealthCheckOutcome
from health_checker_creating import HealthCheckerCreating
from session.session_environment import preserve_session_type
from source.repository_target_resolver import RepositoryTargetResolving

"""
solid-name: CodeHealthCheckServiceFactory
solid-category: factory
solid-description: Assembles prospective health checking with request-scoped session identity preservation.
solid-tags: [hook]
"""


class CodeHealthCheckServiceFactory:
    def make(
        self,
        checker_factory: HealthCheckerCreating[HealthCheckOutcome],
        targets: RepositoryTargetResolving,
        current_directory: Callable[[], Path],
    ) -> CodeHealthCheckRequestChecking:
        return CodeHealthCheckService(
            checker_factory=checker_factory,
            targets=targets,
            current_directory=current_directory,
            session_scope=partial(preserve_session_type, os.environ),
        )
