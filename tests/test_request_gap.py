"""Tests for spacing out requests to the same host."""

import asyncio

import pytest

from pycricinfo import api_helper
from pycricinfo.config import get_settings

PAGE_HOST = "stats.cricinfo.com"
API_HOST = "core.espnuk.org"


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Freeze the clock, and record how long each request waits instead of sleeping."""
    recorded: list[float] = []

    async def _sleep(delay: float) -> None:
        recorded.append(round(delay, 6))

    monkeypatch.setattr(api_helper.time, "monotonic", lambda: 1000.0)
    monkeypatch.setattr(api_helper.asyncio, "sleep", _sleep)
    monkeypatch.setattr(get_settings(), "page_request_interval_seconds", 5.0)
    return recorded


async def _request_slots(*hosts: str) -> None:
    for host in hosts:
        await api_helper._wait_for_request_slot(host)  # noqa: SLF001 - testing the private helper directly


def test_requests_to_same_host_are_spaced_out(sleeps: list[float]) -> None:
    """Test that each request to a host waits for the gap after the one before it."""
    asyncio.run(_request_slots(PAGE_HOST, PAGE_HOST, PAGE_HOST))
    assert sleeps == [5.0, 10.0]


def test_concurrent_requests_queue_behind_each_other(sleeps: list[float]) -> None:
    """Test that requests started together reserve consecutive slots, rather than all starting after one gap."""

    async def _concurrent() -> None:
        await asyncio.gather(*(api_helper._wait_for_request_slot(PAGE_HOST) for _ in range(3)))  # noqa: SLF001

    asyncio.run(_concurrent())
    assert sorted(sleeps) == [5.0, 10.0]


def test_different_hosts_do_not_wait_for_each_other(sleeps: list[float]) -> None:
    """Test that the gap applies per host."""
    asyncio.run(_request_slots(PAGE_HOST, "www.cricinfo.com"))
    assert sleeps == []


def test_api_hosts_use_api_interval(sleeps: list[float], monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that the JSON API hosts use their own interval, which is off by default."""
    asyncio.run(_request_slots(API_HOST, API_HOST))
    assert sleeps == []

    monkeypatch.setattr(get_settings(), "api_request_interval_seconds", 0.5)
    asyncio.run(_request_slots(API_HOST, API_HOST))
    assert sleeps == [0.5]
