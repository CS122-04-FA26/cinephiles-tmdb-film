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

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BucketedStatistic, BucketEnum


class _RuntimeBucket(BucketEnum):
    SHORT = (30, "Short")
    LEAN = (90, "Lean")
    STANDARD = (105, "Standard")
    EXTENDED = (120, "Extended")
    HEAVYWEIGHT = (135, "Heavyweight")
    EPIC = (150, "Epic")


class RuntimeStatistic(BucketedStatistic[_RuntimeBucket]):
    _MIN_SAMPLES: int = 10

    def __init__(self) -> None:
        super().__init__(self._MIN_SAMPLES, _RuntimeBucket)

    def _value(self, movie: Movie) -> Optional[float]:
        # Don't accept runtimes which don't meet a 'movie' standard
        if movie.runtime < _RuntimeBucket.SHORT.lower_bound: return None
        return movie.runtime

    def _format_message(self, converged_key: _RuntimeBucket) -> str:
        return f"You tend to prefer {converged_key.display_name}-length films"

    # -------- Statistical Analysis -------- #

    # This section is considerably important
    # If we just bucket each film, everyone's preferences will claim Standard & Lean,
    # simply because there are more movies of that type being made. To keep statistics
    # fair, we need to tax each bucket by how common they are among all movies made.
    _BASELINE_DISTRIBUTION: dict[_RuntimeBucket, float] = {
        _RuntimeBucket.SHORT: 0.20,
        _RuntimeBucket.LEAN: 0.30,
        _RuntimeBucket.STANDARD: 0.30,
        _RuntimeBucket.EXTENDED: 0.12,
        _RuntimeBucket.HEAVYWEIGHT: 0.05,
        _RuntimeBucket.EPIC: 0.03,
    }

    def _baseline(self, key: _K) -> float:
        return self._BASELINE_DISTRIBUTION[key]
