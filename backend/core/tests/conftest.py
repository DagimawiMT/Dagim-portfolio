"""Shared test fixtures.

Rate limits are stored in the Django cache. The cache keeps its data between
tests in one pytest run, so the throttle history must be cleared before each
test. Without this, requests in one test would use up the limit that another
test needs.
"""

import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def clear_throttle_cache():
    """Start every test with an empty rate-limit history."""
    cache.clear()
    yield
    cache.clear()
