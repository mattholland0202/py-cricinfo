"""Package settings: base URLs, route templates, request headers and match classes."""

from enum import Enum, auto
from functools import lru_cache

from pydantic import BaseModel
from pydantic_settings import BaseSettings


class BaseRoute(Enum):
    """The host a request is made to, which determines the base URL and whether the response is JSON or HTML."""

    core = auto()
    site = auto()
    page = auto()
    stats = auto()


class CoreAPIRoutes(BaseModel):
    """Route templates for the JSON APIs, with `{placeholder}` parameters filled in per request."""

    team: str = "teams/{team_id}"
    team_players: str = "cricket/teams/{team_id}/athletes"
    player: str = "teams/0/athletes/{player_id}"
    match_basic: str = "events/{match_id}"
    match_team: str = "leagues/0/events/{match_id}/competitions/{match_id}/competitors/{team_id}"
    match_team_roster: str = "leagues/0/events/{match_id}/competitions/{match_id}/competitors/{team_id}/roster"
    match_team_all_innings: str = "leagues/0/events/{match_id}/competitions/{match_id}/competitors/{team_id}/linescores"
    match_team_innings: str = (
        "leagues/0/events/{match_id}/competitions/{match_id}/competitors/{team_id}/linescores/0/{innings}"
    )
    match_team_statistics: str = (
        "leagues/{series_id}/events/{match_id}/competitions/{match_id}/competitors/{team_id}/statistics"
    )
    match_player_all_innings: str = (
        "leagues/0/events/{match_id}/competitions/{match_id}/competitors/{team_id}/roster/{player_id}/linescores"
    )
    match_player_innings_statistics: str = (
        "leagues/{series_id}/events/{match_id}/competitions/{match_id}/competitors/{team_id}/"
        "roster/{player_id}/linescores/0/{innings}/statistics/0"
    )
    match_summary: str = "{series_id}/summary?event={match_id}"
    league: str = "leagues/{league_id}"
    league_event: str = "leagues/{league_id}/events/{event_id}"
    play_by_play_page: str = "0/playbyplay?event={match_id}&page={page}&period={innings}"
    venue: str = "venues/{venue_id}"


class PageRoutes(BaseModel):
    """Route templates for HTML pages on the Cricinfo website and Statsguru."""

    player_profile: str = "cricketers/{player_slug}-{player_id}"
    series_in_season: str = "ci/engine/series/index.html?season={season_name};view=season"
    matches_in_series: str = "ci/engine/match/index/series.html?series={series_id}"
    player_stats: str = "ci/engine/player/{player_id}.html?class=11;template=results;type={stat_type}"


class PageHeaders(BaseModel):
    """Browser headers sent with requests, so that they resemble a real browser."""

    user_agent: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:162.0) Gecko/20100101 Firefox/162.0"
    accept: str = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"


class Settings(BaseSettings):
    """Package settings, which can be overridden with environment variables."""

    core_base_route_v2: str = "http://core.espnuk.org/v2/sports/cricket/"
    site_base_route_v2: str = "http://site.api.espn.com/apis/site/v2/sports/cricket/"
    cricinfo_base_route: str = "https://www.cricinfo.com/"
    stats_base_route: str = "https://stats.cricinfo.com/"

    routes: CoreAPIRoutes = CoreAPIRoutes()
    page_routes: PageRoutes = PageRoutes()
    page_headers: PageHeaders = PageHeaders()
    api_response_output_folder: str = "responses"
    port: int = 8000

    # Minimum gap between the start of one request and the next to the same host, within this process
    page_request_interval_seconds: float = 2.0
    api_request_interval_seconds: float = 0.0

    # TODO: Combine with MatchTypeNames enum
    # 11, 12 and 13 have different meanings in API "match_class" and the records/StatsGuru section
    match_classes: dict[int, str] = {
        1: "Test",
        2: "ODI",
        3: "T20I",
        4: "First Class",
        5: "List A",
        6: "T20",
        8: "Women's Test",
        9: "Women's ODI",
        10: "Women's T20I",
        11: "Combined Test, ODI and T20I",  # aka: Other Matches (multi-day)
        12: "Combined First Class, List A and T20",  # aka: Other one-day/limited-overs matches
        13: "All cricket, including minor cricket",  # aka: Other Twenty20 matches
        14: "Youth Test",  # matches will have generalId: 11
        15: "Youth ODI",  # matches will have generalId: 12
        20: "Under 19s Youth Test",
        21: "Under 19s Youth ODI",
        22: "Youth T20",
        23: "Women's T20",
    }


@lru_cache
def get_settings() -> Settings:
    """
    Get the package settings, which are created once and then cached.

    Returns
    -------
    Settings
        The package settings
    """
    return Settings()
