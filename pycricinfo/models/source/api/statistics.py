"""Models for the lists of named statistics attached to Team and Player innings."""

from abc import ABC

from pydantic import BaseModel, Field, computed_field

from pycricinfo.models.source.api.batting import BattingDetails
from pycricinfo.models.source.api.bowling import BowlingDetails
from pycricinfo.models.source.api.common import CCBaseModel
from pycricinfo.models.source.api.team import TeamOver

BATTING_STAT_NAMES: list[str] = [
    "ballsFaced",
    "batted",
    "battingPosition",
    "dismissal",
    "dismissalCard",
    "ducks",
    "fielderKeeper",
    "fielderSub",
    "fiftyPlus",
    "fours",
    "hundreds",
    "innings",
    "inningsNumber",
    "minutes",
    "notouts",
    "outs",
    "retiredDescription",
    "runs",
    "sixes",
    "strikeRate",
]
""" All possible names of statistics within a batting innings """

BOWLING_STAT_NAMES: list[str] = [
    "balls",
    "bowled",
    "bowlingPosition",
    "bpo",
    "caught",
    "caughtFielder",
    "caughtKeeper",
    "conceded",
    "dismissals",
    "dots",
    "economyRate",
    "fielded",
    "fiveWickets",
    "fourPlusWickets",
    "foursConceded",
    "illegalOverLimit",
    "inningsBowled",
    "inningsFielded",
    "inningsNumber",
    "maidens",
    "noballs",
    "overs",
    "sixesConceded",
    "stumped",
    "tenWickets",
    "wickets",
    "wides",
]
""" All possible names of statistics within a bowling innings """

TEAM_STAT_NAMES: list[str] = [
    "ballLimit",
    "balls",
    "bpo",
    "byes",
    "extras",
    "lead",
    "legbyes",
    "liveCurrent",
    "minutes",
    "miscounted",
    "noballs",
    "oldPenaltyOrBonus",
    "overLimit",
    "overLimitRunRate",
    "overSplitLimit",
    "overs",
    "oversDocked",
    "penalties",
    "penaltiesFieldEnd",
    "penaltiesFieldStart",
    "runRate",
    "runs",
    "target",
    "targetachievedMinutes",
    "targetachievedOvers",
    "targetachievedRuns",
    "targetachievedWickets",
    "wickets",
    "wides",
]
""" All possible names of statistics within an overall Team innings """


class BasicStatistic(CCBaseModel):
    """Details of a single statistic entry, such as balls bowled or runs scored."""

    name: str = Field(
        description=(
            "The name of this statistic. One of the values from BATTING_STAT_NAMES, "
            "BOWLING_STAT_NAMES or TEAM_STAT_NAMES"
        )
    )
    display_value: str | None = Field(
        default=None, description="How this value should be displayed, if different from the raw value itself"
    )
    value: int | str | float = Field(
        description="The actual value of the statistic, with the type varying as appropriate"
    )


class StatsCategory(BaseModel):
    """A category of statistics."""

    name: str = Field(description="The name of this group of statistics, such as 'general', 'batting' or 'bowling'")
    stats: list[BasicStatistic] = Field(description="The list of stats in this category")

    def get_stat(self, name: str) -> int | str | float | None:
        """
        Find a matching stat within this category.

        Parameters
        ----------
        name : str
            The name of the stat to find

        Returns
        -------
        int | str | float | None
            The value of the matching stat, if found, otherwise None
        """
        return next((s.value for s in self.stats if s.name == name), None)


class StatsCategoryContainer(ABC, BaseModel):
    """
    A container for a category of statistics.

    Source data nests this to an extra level, and in theory there could be more than one category of stats, although
    in practice this never seems to be the case. This layer of model isn't really needed.
    """

    id: str = Field(description="The ID of this container of stats categories, which seems to always be 0")
    name: str = Field(description="The name of this container of stats categories, which seems to always be 'Total'")
    abbreviation: str = Field(
        description="The abbreviation of this container of stats categories, which seems to always be 'Total'"
    )
    categories: list[StatsCategory] = Field(
        description="The list of stats categories, which in practice seems to only ever contain one entry"
    )

    @computed_field
    @property
    def first_category(self) -> StatsCategory | None:
        """The first category in this container."""
        return next(iter(self.categories), None)

    def find(self, name: str) -> int | str | float | None:
        """
        Find a matching stat within the first category.

        Parameters
        ----------
        name : str
            The name of the stat to find

        Returns
        -------
        int | str | float | None
            The value of the matching stat, if found, otherwise None
        """
        first_category = self.first_category
        return first_category.get_stat(name) if first_category else None


class PlayerStatisticsCategoryContainer(StatsCategoryContainer):
    """
    A container for a category of statistics specific to a Player's innings.

    It adds optional properties for batting or bowling, depending on the innings type.
    """

    batting: BattingDetails | None = Field(
        default=None,
        description="Extra statistics representing a batting innings, such as shot locations and runs breakdown",
    )
    bowling: BowlingDetails | None = Field(
        default=None,
        description="Extra statistics representing a bowling innings, such as delivery pitch map details",
    )

    def find(self, name: str) -> int | str | float | None:
        """
        Find a statistic in the primary category, or an attribute of the batting or bowling extensions.

        Parameters
        ----------
        name : str
            The name of the stat to find. Just a name if searching within the primary base container, otherwise starting
            with "batting." or "bowling." to search in those extensions

        Returns
        -------
        int | str | float | None
            The value of the matching stat, if found, otherwise None
        """
        split: list[str] = name.split(".")
        if len(split) == 1:
            return super().find(name)

        if split[0] == ("batting"):
            return getattr(self.batting, split[1]) if self.batting else None

        if split[0] == ("bowling"):
            return getattr(self.bowling, split[1]) if self.bowling else None
        return None


class TeamStatisticsCategory(StatsCategoryContainer):
    """A container for a category of statistics specific to a Team's innings, adding an optional property for Overs."""

    overs: list[list[TeamOver]] = Field(
        description=(
            "The breakdown of overs in the innings. Source data is a list of lists, outer always seems "
            "to be of length 1."
        )
    )
