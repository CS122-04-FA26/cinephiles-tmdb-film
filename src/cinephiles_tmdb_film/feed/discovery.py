"""
Project: cinephiles-tmdb-film
File: discovery.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-14
"""

from random import Random

from typing import TypeVar, Generic
from enum import Enum
from datetime import datetime
from itertools import product

from cinephiles_tmdb_film.utils.util import swap, RANDOM

_CURRENT_YEAR: int = datetime.now().year


class _TMDBSort(str, Enum):
    POPULARITY = "popularity.desc"
    TOP_RATED = "vote_average.desc"
    REVENUE = "revenue.desc"
    FRESH = "primary_release_date.desc"


class _TMDBGenre(int, Enum):
    ACTION = 28
    ADVENTURE = 12
    ANIMATION = 16
    COMEDY = 35
    CRIME = 80
    DRAMA = 18
    FANTASY = 14
    HORROR = 27
    MYSTERY = 964
    ROMANCE = 10749
    SCI_FI = 878
    THRILLER = 53
    WESTERN = 37


class _TMDBPeriod(Enum):
    CLASSICS = (1900, 1969)
    SEVENTIES = (1970, 1979)
    EIGHTIES = (1980, 1989)
    NINETIES = (1990, 1999)
    TWO_THOUSANDS = (2000, 2009)
    TWENTY_TENS = (2010, 2019)
    PRESENT = (2020, None)

    @property
    def date_range(self) -> dict:
        DATE_FMT: str = "%Y-%m-%d"  # yyyy-mm-dd
        start_year, end_year = self.value
        gte: str = datetime(start_year, 1, 1).strftime(DATE_FMT)
        lte: str = datetime(end_year or _CURRENT_YEAR, 12, 31).strftime(DATE_FMT)
        return {
            "primary_release_date.gte": gte,
            "primary_release_date.lte": lte
        }


_E = TypeVar("_E")


class Deck(Generic[_E]):
    def __init__(self, elements: list[_E], rng: Random) -> None:
        """
        :param elements: Complete list of elements to be included
        :param rng: Random number generator
        """
        self.__elements: list[_E] = elements.copy()
        self.__size: int = len(elements)
        self.__rng: Random = rng
        self.__wall: int = 0  # boundary of expended elements

    def draw(self) -> _E:
        """
        :return: Random element from the deck, self-shuffling
        """
        if self.__wall >= self.__size:  # deck is exhausted of elements
            self.__wall = 0
        index: int = self.__rng.randrange(self.__wall, self.__size)
        element: _E = self.__elements[index]
        swap(self.__elements, index, self.__wall)
        self.__wall += 1
        return element


class Discovery:
    def __init__(self) -> None:
        # Every combination of search parameters, randomized
        self.__lenses: Deck = Deck(list(product(_TMDBSort, _TMDBGenre, _TMDBPeriod)), RANDOM)
        for i in range(1000): print(self.__lenses.draw())
