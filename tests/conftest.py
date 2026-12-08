"""Shared test fixtures."""

import pytest

from pycricinfo import api_helper
from pycricinfo.config import get_settings


@pytest.fixture(autouse=True)
def _no_request_gap(monkeypatch: pytest.MonkeyPatch) -> None:
    """Turn off the gap between requests to the same host, and forget the times of earlier requests."""
    monkeypatch.setattr(get_settings(), "page_request_interval_seconds", 0.0)
    monkeypatch.setattr(get_settings(), "api_request_interval_seconds", 0.0)
    monkeypatch.setattr(api_helper, "_next_request_times", {})
