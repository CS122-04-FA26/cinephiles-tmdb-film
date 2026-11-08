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


class _Bucket(Enum):
    SHORT = (30, 90, "Short")
    LEAN = (90, 105, "Lean")
    STANDARD = (105, 120, "Standard")
    EXTENDED = (120, 135, "Extended")
    HEAVYWEIGHT = (135, 150, "Heavyweight")
    EPIC = (150, INF, "Epic")

    def __init__(self, min_runtime: float, max_runtime: float, display_name: str):
        self.min_runtime: float = min_runtime
        self.max_runtime: float = max_runtime
        self.display_name: str = display_name


class RuntimeStatistic(BaseStatistic):
    _MIN_SAMPLES: int = 10

    def __init__(self) -> None:
        super().__init__(self._MIN_SAMPLES)
        self.__counters: Counter[_Bucket] = Counter()

    def accept(self, movie: Movie) -> None:
        # Don't accept invalid runtimes
        if movie.runtime < _Bucket.SHORT.min_runtime: return
        self._samples += 1
        # Find out which bucket this movie's runtime belongs to
        bucket: _Bucket = self._classify_by_runtime(movie.runtime)
        self.__counters[bucket] += 1

    def _get_message(self) -> Optional[str]:
        convergence: Optional[_Bucket] = self._find_convergence()
        if convergence is None: return None
        return f"You tend to prefer {convergence.display_name}-length films"

    # -------- Statistical Analysis -------- #

    # This section is considerably important
    # If we just bucket each film, everyone's preferences will claim Standard & Lean,
    # simply because there are more movies of that type being made. To keep statistics
    # fair, we need to tax each bucket by how common they are among all movies made.
    _BASELINE_DISTRIBUTION: dict[_Bucket, float] = {
        _Bucket.SHORT: 0.20,
        _Bucket.LEAN: 0.30,
        _Bucket.STANDARD: 0.30,
        _Bucket.EXTENDED: 0.12,
        _Bucket.HEAVYWEIGHT: 0.05,
        _Bucket.EPIC: 0.03,
    }

    _DOMINANCE_THRESHOLD: float = 0.3  # Total sample% share the 1st place bucket must have for convergence
    _SEPARATION_THRESHOLD: float = 0.15  # Total sample% distance 1st & 2nd place buckets must have for convergence

    _buckets_by_runtime: tuple[_Bucket] = tuple(sorted(_Bucket, key = lambda b: b.min_runtime))

    def _classify_by_runtime(self, runtime: float) -> _Bucket:  # uses binary search to find bucket quickly
        index: int = bisect_right(self._buckets_by_runtime, runtime, key = lambda b: b.min_runtime)
        return self._buckets_by_runtime[index - 1]

    def _find_convergence(self) -> Optional[_Bucket]:  # Find the bucket which embodies viewer preferences
        if not self.__counters: return None
        # edge case: only one bucket has been deposited into, automatic convergence
        if len(self.__counters) <= 1: return next(iter(self.__counters))
        # There are few epics and tons of standard-length movies, thus we have to scale the scores
        scaled_buckets: dict[_Bucket, float] = {  # Scale bucket frequency by the baseline distribution
            k: v / self._BASELINE_DISTRIBUTION[k] for k, v in self.__counters.items()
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
