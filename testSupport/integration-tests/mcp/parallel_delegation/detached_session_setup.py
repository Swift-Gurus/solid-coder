"""Prepares isolated detached workers and releases them at test cleanup."""

import pytest
from parallel_delegation.detached_session_fixture_factory import (
    DetachedSessionFixtureFactory,
)


@pytest.fixture
def detached_session(tmp_path, monkeypatch, request):
    fixture = DetachedSessionFixtureFactory().make(
        tmp_path, monkeypatch, **getattr(request, "param", {})
    )
    request.addfinalizer(fixture.workers.finish)
    return fixture
