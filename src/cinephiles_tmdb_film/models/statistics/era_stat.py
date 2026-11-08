"""
Project: cinephiles-tmdb-film
File: era_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

import math
from functools import cache

from typing import Optional
from enum import Enum
from bisect import bisect_right
from collections import Counter
from datetime import datetime

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic
from cinephiles_tmdb_film.utils.constants import INF


class _Bucket(Enum):
    SILENT = (1888, 1929, "Silent")
    GOLDEN_AGE = (1930, 1959, "Golden")
    NEW_AGE_HOLLYWOOD = (1960, 1979, "New Age Hollywood")
    BLOCKBUSTER = (1980, 1999, "Blockbuster")
    DIGITAL = (2000, 2019, "Digital")
    CONTEMPORARY = (2020, INF, "Contemporary")

    def __init__(self, year_range_start: int, year_range_end: int, display_name: str):
        self.year_range_start: int = year_range_start
        self.year_range_end: int = year_range_end
        self.display_name: str = display_name


class EraStatistic(BaseStatistic):
    _MIN_SAMPLES: int = 8

    def __init__(self) -> None:
        super().__init__(self._MIN_SAMPLES)
        self.__counters: Counter[_Bucket] = Counter()

    def accept(self, movie: Movie) -> None:
        try:
            date: datetime = datetime.strptime(movie.release_date, "%Y-%m-%d")
            if date.year < _Bucket.SILENT.year_range_start: return  # invalid year
        except ValueError: return  # invalid date
        self._samples += 1
        # Find out which bucket this movie's release year belongs to
        bucket: _Bucket = self._classify_by_year(date.year)
        self.__counters[bucket] += 1

    def _get_message(self) -> Optional[str]:
        convergence: Optional[_Bucket] = self._find_convergence()
        if convergence is None: return None
        return f"You tend to prefer {convergence.display_name}-era films"

    # -------- Statistical Analysis -------- #

    # This section is considerably important
    # If we just bucket each film, there will be massive recency biases, simply because
    # the majority of films modern people see are from our own respective eras. Therefore,
    # in order to be fair, we must tax each bucket by how distant their year is from today.

    _GRAPH_PADDING: float = 0.15  # minimum floor & ceiling for baseline distribution
    _INFLECTION: float = 0.6  # inflection - centerpoint where graph flexes
    _STEEPNESS: float = 10.0  # steepness - how steep the graph's flex is

    _current_year: int = datetime.now().year

    @classmethod
    def _calculate_baseline_distribution(cls, bucket: _Bucket) -> float:
        """
        Mathematical Expression:
                    1 - 2p
        p + -------------------------
                     -k ( x - v)
                1 + e^

        where k=STEEPNESS, p=PADDING, v=INFLECTION
        """
        start, end = bucket.year_range_start, bucket.year_range_end
        era_year: float = (start + (end if end != INF else cls._current_year)) / 2  # inf protection
        start_year: int = _Bucket.SILENT.year_range_start
        # normalize the year to [0.0, 1.0] to make it easier to use
        normalized_year: float = (era_year - start_year) / (cls._current_year - start_year)
        return cls._GRAPH_PADDING + ((1 - 2 * cls._GRAPH_PADDING)
                                     / (1 + math.e ** (-cls._STEEPNESS * (normalized_year - cls._INFLECTION))))

    @classmethod
    @cache
    def _baseline_distribution(cls) -> dict[_Bucket, float]:
        return { k: cls._calculate_baseline_distribution(k) for k in _Bucket }

    _DOMINANCE_THRESHOLD: float = 0.3  # Total sample% share the 1st place bucket must have for convergence
    _SEPARATION_THRESHOLD: float = 0.15  # Total sample% distance 1st & 2nd place buckets must have for convergence

    _buckets_by_era: tuple[_Bucket] = tuple(sorted(_Bucket, key = lambda b: b.year_range_start))

    def _classify_by_year(self, year: int) -> _Bucket:  # uses binary search to find bucket quickly
        index: int = bisect_right(self._buckets_by_era, year, key = lambda b: b.year_range_start)
        return self._buckets_by_era[index - 1]

    def _find_convergence(self) -> Optional[_Bucket]:  # Find the bucket which embodies viewer preferences
        if not self.__counters: return None
        # edge case: only one bucket has been deposited into, automatic convergence
        if len(self.__counters) <= 1: return next(iter(self.__counters))
        # There are few epics and tons of standard-length movies, thus we have to scale the scores
        scaled_buckets: dict[_Bucket, float] = {  # Scale bucket frequency by the baseline distribution
            k: v / self._baseline_distribution()[k] for k, v in self.__counters.items()
        }
        total_bucket_score: float = sum(scaled_buckets.values())
        proportioned_buckets: dict[_Bucket, float] = {
            k: v / total_bucket_score
            for k, v in scaled_buckets.items()
        }
        sorted_buckets: list[_Bucket] = sorted(
            proportioned_buckets, key = lambda b: proportioned_buckets[b], reverse = True)
        top_proportion: float = proportioned_buckets[sorted_buckets[0]]

        if top_proportion < self._DOMINANCE_THRESHOLD: return None  # Winner has to win overall by a large margin
        snd_proportion: float = proportioned_buckets[sorted_buckets[1]]
        if (top_proportion - snd_proportion) < self._SEPARATION_THRESHOLD: return None  # Winner must gap 2nd place

        return sorted_buckets[0]
