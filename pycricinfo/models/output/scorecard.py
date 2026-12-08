"""Output models for a match scorecard, built from the source models."""

import html
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field, model_validator

from pycricinfo.models.output.common import HeaderlessTableMixin
from pycricinfo.models.output.innings import CricinfoBattingInnings, CricinfoBowlingInnings, CricinfoInnings, Innings
from pycricinfo.models.source.api.roster import MatchPlayer, TeamLineup

if TYPE_CHECKING:
    from pycricinfo.models.source.api.match import Match


class Scorecard(BaseModel, HeaderlessTableMixin):
    """A match scorecard, with a title, result summary and each innings."""

    title: str | None = Field(
        description="The title for the scorecard, usually match details, including teams"
        "and dates. e.g.) 3rd Test, West Indies tour of England at Birmingham, Jul 26-28 2024 "
    )
    summary: str | None = Field(description="A summary of the result of the match, e.g.) 'India won by 5 wickets'")
    innings: list[Innings]

    def show(self, **kwargs: bool) -> None:
        """
        Print the scorecard as a PrettyTable, including the title and summary.

        Parameters
        ----------
        **kwargs : bool
            Supports parameters to customise the columns of the scorecard table:
            - include_batting_minutes : bool
            - include_bowling_dots : bool
        """
        self.print_headerless_table([(self.title, True), (self.summary, False)])

        for innings in self.innings:
            innings.show(**kwargs)


class CricinfoScorecard(Scorecard):
    """A match scorecard, built from a Match from the Cricinfo API."""

    @model_validator(mode="before")
    @classmethod
    def create(cls, data: dict) -> dict:
        """
        Run before Pydantic validation to create the required fields in the data dictionary.

        Transforms input data into a Scorecard, extracting details from a Match object.

        Parameters
        ----------
        data : dict
            The input data being validated into this model. It should contain a "match" key with a Match object.

        Raises
        ------
        ValueError
            If the "match" key is not present in the input data.

        Returns
        -------
        dict
            The transformed data dictionary with the required fields for a CricinfoScorecard, which Pydantic can
            now validate.
        """
        match: Match = data["match"]
        if not match:
            msg = "Match data is required to create a CricinfoScorecard."
            raise ValueError(msg)

        data["title"] = html.unescape(match.header.description)
        data["summary"] = html.unescape(match.summary)

        innings = []
        for i in range(1, 3 if match.header.competition.limited_overs else 5):
            response = match.header.get_batting_innings_by_number(i)
            if not response:
                continue

            team, team_innings = response
            innings.append(
                CricinfoInnings.model_validate(
                    {
                        "number": i,
                        "team": team,
                        "batting_team_name": team.display_name,
                        "batting_score": team_innings.runs,
                        "wickets": team_innings.wickets,
                        "overs": team_innings.overs,
                        "innings": team_innings,
                        "declared": team_innings.declared,
                        "follow_on": team_innings.follow_on,
                    }
                )
            )
        innings_by_number = {i.number: i for i in innings}
        for roster in match.rosters:
            cls._enrich_innings_with_lineups(innings_by_number, roster)

        data["innings"] = innings
        return data

    @classmethod
    def _enrich_innings_with_lineups(cls, innings: dict[int, CricinfoInnings], lineup: TeamLineup) -> None:
        """
        Enrich the innings with player data from the team lineup.

        The innings will be updated in place, adding batters and bowlers based on the players in the lineup.

        Parameters
        ----------
        innings : dict[int, CricinfoInnings]
            All innings in the match, keyed by innings number, which will be enriched with player data.
        lineup : TeamLineup
            The team lineup containing player data to enrich the innings with.
        """
        for player in lineup.players:
            cls._enrich_innings_for_player(innings, player)

    @classmethod
    def _enrich_innings_for_player(cls, innings: dict[int, CricinfoInnings], player: MatchPlayer) -> None:
        """
        Enrich the innings with data for a specific player.

        The innings will be updated in place, adding batting or bowling rows based on this player's data.

        Parameters
        ----------
        innings : dict[int, CricinfoInnings]
            All innings in the match, keyed by innings number, which will be enriched with player data.
        player : MatchPlayer
            The player whose data will be used to enrich the innings.
        """
        for player_innings in player.innings:
            # Skip periods that aren't in the scorecard, e.g. super overs in limited overs matches
            team_innings = innings.get(player_innings.period)
            if team_innings is None:
                continue

            if player_innings.is_batting_innings:
                bat = CricinfoBattingInnings.model_validate(
                    {
                        "player": player.athlete,
                        "display_name": player.athlete.display_name,
                        "player_id": player.athlete.id,
                        "captain": player.captain,
                        "keeper": player.keeper,
                        "player_innings": player_innings,
                        "absent": player_innings.absent,
                        "retired_hurt": player_innings.retired_hurt,
                    }
                )
                team_innings.batters.append(bat)
            elif player_innings.bowled:
                bowl = CricinfoBowlingInnings.model_validate(
                    {
                        "player": player.athlete,
                        "display_name": player.athlete.display_name,
                        "player_id": player.athlete.id,
                        "player_innings": player_innings,
                    }
                )
                team_innings.bowlers.append(bowl)
