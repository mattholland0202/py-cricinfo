"""Tests for the exceptions raised when Cricinfo refuses a request, and fetching career pages one at a time."""

import asyncio
from http import HTTPStatus
from pathlib import Path

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pycricinfo import api_helper, player_stats_pages
from pycricinfo.config import BaseRoute, get_settings
from pycricinfo.exceptions import CricinfoAPIException, CricinfoBlockedException, CricinfoRateLimitedException

BOT_PROTECTION_PAGE = "<html><head><title>Access Denied</title></head><body>errors.edgesuite.net</body></html>"


@pytest.fixture(autouse=True)
def _no_browser_tls_retry(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Stop the curl_cffi retry making a real request, and write responses to a temporary folder."""

    async def _no_retry(**_: str) -> None:
        return None

    monkeypatch.setattr(api_helper, "_retry_with_browser_tls", _no_retry)
    monkeypatch.setattr(get_settings(), "api_response_output_folder", str(tmp_path))


async def _handler(request: web.Request) -> web.Response:
    page = request.match_info["page"]
    if page == "rate-limited":
        return web.Response(status=HTTPStatus.TOO_MANY_REQUESTS, text="Too many requests")
    if page == "forbidden":
        return web.Response(status=HTTPStatus.FORBIDDEN, text="Forbidden")
    if page == "bot-protection":
        return web.Response(text=BOT_PROTECTION_PAGE, content_type="text/html")
    return web.Response(status=HTTPStatus.INTERNAL_SERVER_ERROR, text="Server error")


async def _get_stats_page(page: str, monkeypatch: pytest.MonkeyPatch) -> str:
    app = web.Application()
    app.router.add_get("/{page}", _handler)
    async with TestServer(app) as server, aiohttp.ClientSession() as session:
        monkeypatch.setattr(get_settings(), "stats_base_route", str(server.make_url("/")))
        return await api_helper.get_request(page, base_route=BaseRoute.stats, session=session)


@pytest.mark.parametrize(
    ("page", "exception_type", "status_code"),
    [
        ("rate-limited", CricinfoRateLimitedException, HTTPStatus.TOO_MANY_REQUESTS),
        ("forbidden", CricinfoBlockedException, HTTPStatus.FORBIDDEN),
        ("bot-protection", CricinfoBlockedException, HTTPStatus.FORBIDDEN),
        ("server-error", CricinfoAPIException, HTTPStatus.INTERNAL_SERVER_ERROR),
    ],
)
def test_refused_request_raises_specific_exception(
    page: str, exception_type: type[CricinfoAPIException], status_code: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Test that a refused request raises its specific exception type, which is still a CricinfoAPIException."""
    with pytest.raises(CricinfoAPIException) as exc_info:
        asyncio.run(_get_stats_page(page, monkeypatch))
    assert type(exc_info.value) is exception_type
    assert exc_info.value.status_code == status_code


def test_career_pages_fetched_in_turn_and_stop_when_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that career pages are requested one at a time, and the rest aren't requested after a refusal."""
    requested: list[str] = []
    in_flight = 0

    async def _fetch_stats_page(player_id: int, stat_type: str, _: aiohttp.ClientSession) -> str:
        nonlocal in_flight
        requested.append(stat_type)
        in_flight += 1
        assert in_flight == 1, "Career pages were requested concurrently"
        await asyncio.sleep(0)
        in_flight -= 1
        if stat_type == "bowling":
            raise CricinfoBlockedException(HTTPStatus.FORBIDDEN, f"{player_id}/{stat_type}", BOT_PROTECTION_PAGE)
        return ""

    monkeypatch.setattr(player_stats_pages, "_fetch_stats_page", _fetch_stats_page)

    with pytest.raises(CricinfoBlockedException):
        asyncio.run(player_stats_pages.get_player_career(253802))
    assert requested == ["batting", "bowling"]
