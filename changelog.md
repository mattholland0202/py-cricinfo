# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.3.0]
### Added
- `CricinfoRateLimitedException` (HTTP 429) and `CricinfoBlockedException` (HTTP 403, or a bot-protection page),
  raised when Cricinfo refuses a request. Both subclass `CricinfoAPIException`, so existing handlers still catch them.
  They are exported from the `pycricinfo` package along with `CricinfoAPIException`
- A minimum gap between requests to the same host, of 2 seconds for HTML pages by default and none for the JSON
  APIs. Set with the `PAGE_REQUEST_INTERVAL_SECONDS` and `API_REQUEST_INTERVAL_SECONDS` environment variables

### Changed
- `get_player_career` fetches the batting, bowling and fielding pages one at a time instead of concurrently, and stops
  at the first page that fails
- Page requests send a Firefox 162 User-Agent, and `curl-cffi` requires at least 0.17.0 for its newer Firefox TLS
  fingerprints
- Update dependencies to their latest versions, and uv and `setup-uv` in the GitHub Actions workflows

### Fixed
- Session warm-up requests the configured `cricinfo_base_route` homepage, rather than a hard-coded
  `www.espncricinfo.com`

## [1.2.0]
### Added
- Type checking with [ty](https://docs.astral.sh/ty/), run in CI and the pre-push hook

### Changed
- `get_request` is typed to return a `dict` for API routes and a `str` for page routes, and accepts `int` route
  parameters
- `CricinfoAPIException.content` can be a `str`, for non-JSON error responses
- `Player.position` can be `None`, matching `Athlete.position`
- Switch to `cricinfo.com` domain, from the old `espncricinfo.com`

### Fixed
- Season page parsing skips a series block without a `data-series-id` or `data-summary-url`, rather than failing
  validation

## [1.1.0]
### Added
- Missing response model on the API route to get a Team for a Match

### Changed
- Update GitHub Actions and Dockerfile to newer versions of libraries
- Enable all Ruff lint rules, and fix the code to pass them. Mostly lots of missing or poorly formatted docstrings.
- Type hints use `X | None` instead of `Optional[X]`

### Fixed
- Requests for split-season pages failed with `TooManyRedirects` due to redirection URL encoding issues

## [1.0.0]
### Fixed
- Bug fixes from a Claude review
    - `--innings` and `--page` arguments to `print_ballbyball` were ignored
    - `--include_batting_minutes` for `print_scorecard` could not be turned off; it now defaults on and can be disabled with `--no-include_batting_minutes`
    - Parameter check on `print_scorecard`
    - `/raw/match_summary` endpoint never filled in the Series ID; it is now `/raw/match_summary/{series_id}/{match_id}`
    - Scorecard innings are matched by innings number rather than list position
    - `batted`, `bowled` and `summary` computed fields returned values not matching their types
    - Non-JSON error responses from the API now raise a `CricinfoAPIException`
    - Browser TLS fallback for Statsguru pages now sends the Statsguru `Origin` header
    - Season page parsing no longer crashes on a Series link without an ID
    - `load_file_and_validate_to_model` and `load_dict_to_model` now raise a `ValidationError` instead of exiting the process
    - `get_play_by_play` return value always matches its `Commentary` return type
    - `TeamFull.current_match` and `TeamFull.current_players_link` are typed as `Optional`
    - Browser TLS fallback now impersonates Firefox rather than Chrome 124, to match the User-Agent
    - API port setting was 8004, rather than the documented 8000 used by the Docker image

### Changed
- Update page request User-Agent to Firefox 157
- Require `curl-cffi>=0.15.0`

## [0.0.40]
### Fixed
- Account for empty fielder in Commentary Dismissal

## [0.0.39]
### Fixed
- Improve comments on player stats code
- Add lenient optional type to handle cases where API responses return empty dicts rather than null, specifically in Commentary response

## [0.0.38]
### Fixed
- Handle Career stats for Players who have only played one format

## [0.0.37]
### Changed
- Move to collecting Player career data from Statsguru instead of page scraping, due to bot detection
- Separate Career into 3 sections for Batting, Bowling and Fielding

### Removed
- The method of fetching Player career data added in `[0.0.35]`

## [0.0.36]
### Fixed
- Use correct types in Career model
- Missing `.gitattributes` file so GitHub ignores test files in language checking

## [0.0.35]
### Added
- Parsing of a Player page to get Career stats

## [0.0.34]
### Added
- Missing fields to Player model

## [0.0.33]
### Added
- Friendly names to `MatchNoteType`
- Tests for ball-by-ball data

### Changed
- Sorted some missing fields and renamed some classes in processing ball-by-ball Commentary

## [0.0.32]
### Fixed
- Correctly parse `playerreplacement` Match Notes, as they have different fields

## [0.0.31]
### Fixed
- Some missing defaults for optional fields

### Changed
- Combined models between `match` and `match_basic`, removing the separate file for the latter

## [0.0.30]
### Added
- Lots more missing comments

### Changed
- Made more fields optional
- Refactored some common models

## [0.0.29]
### Added
- More headers to aim to stop 5xx errors
- Reusable sessions

### Changed
- Moved some imports and altered function names to improve clarity

## [0.0.28]
### Added
- Improved comments
- Git hook to run tests

### Fixed
- URL encoding slash in page request

### Changed
- Browser version in UA

## [0.0.27]
### Changed
- Missing and renamed field in Match Player

## [0.0.26]
### Fixed
- Handle `absent hurt` and `retired hurt` in scorecards

## [0.0.25]
### Added
- Some extra attributes to innings

### Fixed
- Docker publishing

## [0.0.24]
### Added
- Missing match note type
- `DeliveryPlayTypes` for ball-by-ball data

## [0.0.23]
### Changed
- Move `MatchTypeNames` to a better location
- Swap to `aiohttp` for requests, and make library async throughout

## [0.0.22]
### Added
- Function to get a play-by-play page raw, without processing to Pydantic
- Docker build and publishing process for the API

### Changed
- Restructure folders to put models in better locations, and make them available to import in a clearer way

## [0.0.21]
### Added
- More configuration to customise when using

### Fixed
- Various bug fixes after using the package and encountering more inconsistent API responses

## [0.0.20]
### Added
- Additional calculated properties onto Match model

### Changed
- Allow alias validation in all parsed models

## [0.0.19]
### Added
- Parse some extra fields from Matches that were missed
- Extra computed fields and better descriptions and examples

## [0.0.18]
### Fixed
- Fetching seasons that span years - accepting strings and URL encoding slashes
- Matches that were won by an innings (so did not have the full 4) can now be output as scorecards

### Changed
- Moved API routes into their own routers

## [0.0.17]
### Added
- Unit tests for data loading
- `series_id` parameter when fetching matches from Site API - just using 0 for that field has stopped working
- Extract `series_id` when parsing season pages

## [0.0.16]
### Added
- Option to exclude dots from batting output
- Process `declared` and `follow_on` attributes into Innings

## [0.0.15]
### Added
- Parse series page to extract a list of match IDs
- Get extra fields from the basic match API which weren't previously being parsed
- More raw routes - most of the routes required to get match data for a scorecard
- Use arguments to decide whether to include batting minutes in output scorecard

### Changed
- Better exception handling to bring through Cricinfo API status code

## [0.0.14]
### Added
- Extract extra fields to make a fuller scorecard

## [0.0.13]
### Added
- Match Note types as an enum
- Parse partnership and fall of wicket data in Match
- Overs to Scorecard output
- CLI parameters to fetch match from API to print, rather than only supporting existing files

### Changed
- Improved series page parsing to extract match types
- Changed script names

## [0.0.12]
### Added
- Parse Cricinfo season page to print all series in a season
- Generic models for Scorecards indepdent of Cricinfo, so they can be used elsewhere
- Better commenting

### Changed
- Renaming some attributes to what they actually represent rather than the Cricinfo terminology

## [0.0.11]
### Added
- Badges to readme

### Changed
- Simplified some models
- Renamed workspace and GitHub Action

## [0.0.10]
### Added
- Missing links, attributions & information in `pyproject` file
- Detail to `readme.md`

### Changed
- Renamed some folders and added imports to improve ease of use

### Fixed
- Some imports were in the optional section that should have been in main

## [0.0.9]
### Added
- Missing comments

## [0.0.8]
### Added
- Additional API router to return raw responses rather than parsing anything

## [0.0.7]
### Added
- Script to run the API

## [0.0.6]
### Changed
- Moved to `Hatchling` for building

## [0.0.5]
### Changed
- Renamed package to `pycricinfo`

## [0.0.4]
### Added
- Better config for handling Cricinfo API routes
- Models to represent more API entities

### Changed
- Move more logic into `Core` with Pydantic model parsing
- Move to UV package manager
- Format files with Ruff

## [0.0.3]
### Added
- Optional package component to create a wrapper for useful Cricinfo APIs

## [0.0.2]
### Added
- Output play-by-play commentary data

### Changed
- Generate requirements files using `pip-compile`

## [0.0.1]
### Added
- Output a scorecard from the JSON data of a match