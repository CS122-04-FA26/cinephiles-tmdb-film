"""
Project: cinephiles-tmdb-film
File: runtime_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

from typing import Optional
from enum import Enum
from bisect import bisect_right
from collections import Counter

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic
from cinephiles_tmdb_film.utils.constants import INF


class _Bucket(Enum):  # low bucket count here to prevent no convergence
    OBSCURE = (-INF, "Obscure/Cult-Classic")
    MAINSTREAM = (6.6, "Mainstream Popular")
    ACCLAIMED = (7.4, "Critically Acclaimed")
    MASTERPIECE = (8.0, "Critical Masterpiece")

    def __init__(self, score_threshold: float, display_name: str):
        self.score_threshold: float = score_threshold
        self.display_name: str = display_name


class RatingStatistic(BaseStatistic):
    _MIN_SAMPLES: int = 6
    _MIN_SCORE_COUNT: int = 250  # number of users required to rate the film in order for sample to count

    def __init__(self) -> None:
        super().__init__(self._MIN_SAMPLES)
        self.__counters: Counter[_Bucket] = Counter()

    def accept(self, movie: Movie) -> None:
        if movie.vote_count < self._MIN_SCORE_COUNT: return  # reject outliers
        self._samples += 1
        # Find out which bucket this movie's avg rating belongs to
        bucket: _Bucket = self._classify_by_rating(movie.vote_average)
        self.__counters[bucket] += 1

    def _get_message(self) -> Optional[str]:
        convergence: Optional[_Bucket] = self._find_convergence()
        if convergence is None: return None
        return f"You tend to align with TMDB user ratings for {convergence.display_name} films"

    # -------- Statistical Analysis -------- #

    _DOMINANCE_THRESHOLD: float = 0.3  # Total sample% share the 1st place bucket must have for convergence
    _SEPARATION_THRESHOLD: float = 0.15  # Total sample% distance 1st & 2nd place buckets must have for convergence

    _buckets_by_rating: tuple[_Bucket] = tuple(sorted(_Bucket, key = lambda b: b.score_threshold))

    def _classify_by_rating(self, rating: float) -> _Bucket:  # uses binary search to find bucket quickly
        index: int = bisect_right(self._buckets_by_rating, rating, key = lambda b: b.score_threshold)
        return self._buckets_by_rating[index - 1]

    def _find_convergence(self) -> Optional[_Bucket]:  # Find the bucket which embodies viewer preferences
        if not self.__counters: return None
        # edge case: only one bucket has been deposited into, automatic convergence
        if len(self.__counters) <= 1: return next(iter(self.__counters))

        total_bucket_count: int = self.__counters.total()
        first, second = self.__counters.most_common(2)
        first_prop: float = first[1] / total_bucket_count
        second_prop: float = second[1] / total_bucket_count
        if first_prop < self._DOMINANCE_THRESHOLD: return None # Winner has to win overall by a large margin
        if (first_prop - second_prop) < self._SEPARATION_THRESHOLD: return None  # Winner must gap 2nd place

        return first[0]
