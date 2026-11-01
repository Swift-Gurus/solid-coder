"""Registers owning test-support fixtures for composed provenance checks."""

from importlib import import_module

repository_project = import_module(
    "testSupport.mcp-server.source.analysis.provenance.repository_fallback_project"
).repository_project
