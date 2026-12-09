"""Defines creation of the exception resolver matching a declaration."""

from typing import Protocol

from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.rule.rule_exception_resolving import RuleExceptionResolving

"""
solid-name: RuleExceptionResolverMaking
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for creating the exception resolver that matches a rule's declared exception source.
"""


class RuleExceptionResolverMaking(Protocol):
    def make(self, declaration: RuleExceptionDeclaration) -> RuleExceptionResolving: ...
