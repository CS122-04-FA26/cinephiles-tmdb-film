"""
Project: cinephiles-tmdb-film
File: discovery.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-14
"""

from functools import cached_property
from random import Random
from typing import TypeVar, Generic, Iterator, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from itertools import product
from math import ceil
from collections import deque, defaultdict

from cinephiles_tmdb_film.database.favorites import FavoritesRepository
from cinephiles_tmdb_film.models.favorites_manager import FavoritesManager
from cinephiles_tmdb_film.utils.util import swap, RANDOM, require_percentage
from cinephiles_tmdb_film.utils.constants import JSO, CURRENT_DATE, DEBUG_MODE
from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway


class _TMDBSort(Enum):
    POPULARITY = ("popularity.desc", 15)
    TOP_RATED = ("vote_average.desc", 80)
    REVENUE = ("revenue.desc", 15)
    FRESH = ("primary_release_date.desc", 5)

    def __init__(self, sort: str, max_pages: int):
        self.sort = sort
        self.max_pages = max_pages


class _TMDBGenre(Enum):
    ACTION = 28
    ADVENTURE = 12
    ANIMATION = 16
    COMEDY = 35
    CRIME = 80
    DOCUMENTARY = 99
    DRAMA = 18
    FANTASY = 14
    HISTORY = 36
    HORROR = 27
    MYSTERY = 9648
    ROMANCE = 10749
    SCI_FI = 878
    THRILLER = 53
    WAR = 10752
    WESTERN = 37

    @property
    def id(self) -> int:
        return self.value


class _TMDBPeriod(Enum):
    CLASSICS = (1900, 1969)
    SEVENTIES = (1970, 1979)
    EIGHTIES = (1980, 1989)
    NINETIES = (1990, 1999)
    TWO_THOUSANDS = (2000, 2009)
    TWENTY_TENS = (2010, 2019)
    PRESENT = (2020, None)

    @cached_property
    def date_range(self) -> dict:
        DATE_FMT: str = "%Y-%m-%d"  # yyyy-mm-dd
        start_year, end_year = self.value
        gte: str = datetime(start_year, 1, 1).strftime(DATE_FMT)
        if end_year is None:
            lte: str = CURRENT_DATE.strftime(DATE_FMT)
        else: lte: str = datetime(end_year, 12, 31).strftime(DATE_FMT)
        return {
            "primary_release_date.gte": gte,
            "primary_release_date.lte": lte
        }

type _DiscoverType = tuple[_TMDBSort, _TMDBGenre, _TMDBPeriod]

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

_F = TypeVar("_F")


class SlidingWindowCache[_F]:
    def __init__(self, capacity: int):
        """
        :param capacity: Maximum capacity of the cache
        """
        self.__capacity: int = capacity
        self.__queue: deque[_F] = deque()
        self.__keys: set[_F] = set()

    def add(self, element: _F) -> bool:
        if element in self.__keys: return False  # element already inside cache
        if len(self.__queue) >= self.__capacity:
            oldest: _F = self.__queue.popleft()  # move sliding window
            self.__keys.remove(oldest)
        self.__queue.append(element)
        self.__keys.add(element)
        return True

    def __contains__(self, element: _F) -> bool:
        return element in self.__keys


@dataclass(frozen = True)  # const
class CapacityPolicy:
    capacity: int
    low_threshold: float
    high_threshold: float

    def __post_init__(self) -> None:  # bounds checking
        if self.capacity <= 0:
            raise ValueError("capacity must be positive")
        if require_percentage(self.low_threshold) >= require_percentage(self.high_threshold):
            raise ValueError(f"capacity thresholds are not strictly ordered: "
                             f"[{self.low_threshold}, {self.high_threshold}]")

    @cached_property
    def low_capacity(self) -> int:
        return ceil(self.capacity * self.low_threshold)

    @cached_property
    def high_capacity(self) -> int:
        return ceil(self.capacity * self.high_threshold)


class DiscoveryPool:
    _DEFAULT_CAPACITY: int = 500  # maximum capacity of the pool
    _DEFAULT_LOW_CAP_THRESH: float = 0.25
    _DEFAULT_HIGH_CAP_THRESH: float = 0.8
    _GENRE_CAPACITY_TOLERANCE: float = 1.2  # % share of movies by genre that we'll allow per bucket
    _RECENCY_BARRIER: int = 96  # amount of movies shown before user can encounter the same one again
    _POUR_RECHARGE_INTERVAL: int = 10  # number of films to distribute before a fill is automatically called
    _MAX_PAGES_GUESS: int = 5  # on every first lens request, we must guess a page number without knowing total pages

    def __init__(self, gateway: TMDBGateway, favorites: FavoritesManager | FavoritesRepository,
                 capacity: Optional[int] = None,
                 low_cap_thresh: Optional[float] = None, high_cap_thresh: Optional[float] = None) -> None:
        unique_combos: list[_DiscoverType] = list(product(_TMDBSort, _TMDBGenre, _TMDBPeriod))
        # -------- Discovery Pool -------- #
        self.__buckets: defaultdict[_TMDBGenre, list[int]] = defaultdict(list)
        self.__pool_movies: set[int] = set()
        self.__capacity: CapacityPolicy = self._init_movie_capacity(capacity, low_cap_thresh, high_cap_thresh)
        self.__recharge_level: int = 0  # counter which triggers automatic fill() recharges
        # -------- API Request Controls -------- #
        self.__gateway: TMDBGateway = gateway
        self.__lenses: Deck[_DiscoverType] = Deck(unique_combos, RANDOM)  # variations of discovery requests
        self.__pages: dict[_DiscoverType, int] = dict()  # indicates how many pages have valid data for each request
        # -------- Movie Exclusion Mechanisms -------- #
        self.__seen_cache: SlidingWindowCache = SlidingWindowCache(self._RECENCY_BARRIER)
        self.__favorites: FavoritesManager | FavoritesRepository = favorites

    def fill(self) -> None:
        """
        Attempts to replenish some of the movie pool with a batch of  movies

        The maximum amount of movies that can be added through a fill call is 20.
        This number can be reduced from the following circumstances:
        * A movie is filtered out because user has it added to favorites
        * A movie is filtered out because user has seen it too recently
        * We landed on a partially-filled or empty TMDB discover results page

        Fill will be called automatically if pour cannot maintain a healthy level
        """
        if self.full: return
        if DEBUG_MODE:
            status: str = "Full" if self.full else ("Healthy" if self.healthy else "Empty")
            print(f"Discovery Pool Capacity ({len(self.__pool_movies)}/{self.__capacity.capacity}) ({status})")
        lens: _DiscoverType = self._get_next_lens()
        jso: JSO = self._discover_movies(lens)
        # Remember page count for next time, and cap pages to reasonable values
        self.__pages[lens] = min(jso["total_pages"], lens[0].max_pages)
        ids: set[int] = set(e["id"] for e in jso["results"])  # unique assurance
        movies: list[int] = list(e for e in ids  # bring in fresh movies that the user doesn't have familiarity with
                                 if not (e in self.__favorites or e in self.__pool_movies or e in self.__seen_cache))
        self.__pool_movies.update(movies)
        self.__buckets[lens[1]].extend(movies)

    def pour(self) -> Iterator[int]:
        """
        :see: DiscoveryPool.drip()
        :return: Iterator of movies from the pool, each of a random genre
        """
        while True: yield self.drip()

    def drip(self) -> int:
        """
        Drops a random movie from the pool, ensuring pool size integrity

        Dropped movie is of a random genre, of which the pool has supply.
        Fills the pool to the lowest threshold if low pool integrity.
        Occasionally passively calls fill() to keep up with drip demand.

        :return: Movie ID of a random genre from the current pool
        """
        while not self.healthy: self.fill()
        if not self.full:
            self.__recharge_level += 1
            if self.__recharge_level >= self._POUR_RECHARGE_INTERVAL:
                self.fill()  # passively refill every few pours
                self.__recharge_level = 0
        buckets: list[list[int]] = list(l for l in self.__buckets.values() if l)
        movies: list[int] = buckets[RANDOM.randrange(len(buckets))]  # choose a random genre
        num_movies: int = len(movies)
        index: int = RANDOM.randrange(num_movies)
        swap(movies, index, num_movies - 1)  # O(1) removal
        movie: int = movies.pop()
        self.__pool_movies.remove(movie)  # cleanup
        self.__seen_cache.add(movie)  # prevent this movie from being recommended for a while
        return movie

    def _get_next_lens(self) -> _DiscoverType:  # find a genre that the pool has low supply of
        while True:
            lens: _DiscoverType = self.__lenses.draw()  # random lens
            genre: _TMDBGenre = lens[1]
            avg_count_per_genre: float = len(self.__pool_movies) / len(_TMDBGenre)
            genre_count: int = len(self.__buckets[genre])
            if genre_count <= avg_count_per_genre * self._GENRE_CAPACITY_TOLERANCE:  # '<=' safe with 0's
                return lens  # guaranteed to be found within O(N), where N=len(_TMDBGenre)

    def _discover_movies(self, lens: _DiscoverType) -> JSO:  # assorted movies
        sort, genre, period = lens
        max_pages: int = self.__pages.get(lens) or self._MAX_PAGES_GUESS  # very first request is a guess
        return self.__gateway.discover_movies(period.date_range | {
            "sort_by": sort.sort,
            "with_genres": str(genre.value),  # bizarrely, must be passed as a string
            "page": RANDOM.randint(1, max_pages)  # try a random page
        })

    @property
    def full(self) -> bool:
        """
        :return: True if the pool should not accept any additional films
        """
        return len(self.__pool_movies) >= self.__capacity.high_capacity

    @property
    def healthy(self) -> bool:
        """
        :return: True if the pool has a bare minimum amount of films
        """
        return len(self.__pool_movies) >= self.__capacity.low_capacity

    def _init_movie_capacity(self, capacity: Optional[int] = None, low_thresh: Optional[float] = None,
                             high_thresh: Optional[float] = None) -> CapacityPolicy:
        return CapacityPolicy(
            self._DEFAULT_CAPACITY if capacity is None else capacity,
            self._DEFAULT_LOW_CAP_THRESH if low_thresh is None else low_thresh,
            self._DEFAULT_HIGH_CAP_THRESH if high_thresh is None else high_thresh
        )

    def __len__(self) -> int: return len(self.__pool_movies)
