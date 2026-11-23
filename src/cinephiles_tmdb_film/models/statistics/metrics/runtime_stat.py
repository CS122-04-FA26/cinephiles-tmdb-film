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
    CONCISE = (90, "Concise")
    STANDARD = (105, "Standard")
    EXTENDED = (120, "Extended")
    LENGTHY = (135, "Lengthy")
    EPIC = (150, "Epic")


class RuntimeStatistic(BucketedStatistic[_RuntimeBucket]):
    _DEFAULT_MIN_SAMPLES: int = 10
    _DEFAULT_TITLE: str = "Preferred Film Length"

    def __init__(self, title: Optional[str] = None, min_samples: Optional[int] = None,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None) -> None:
        """
        :param title: (Optional) Subject name of what the statistic is measuring
        :param min_samples: (Optional) Sample size which must be met or exceeded before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        """
        super().__init__(self._DEFAULT_TITLE if title is None else title,
                         self._DEFAULT_MIN_SAMPLES if min_samples is None else min_samples,
                         _RuntimeBucket, dominance_thresh, separation_thresh)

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
        _RuntimeBucket.CONCISE: 0.30,
        _RuntimeBucket.STANDARD: 0.30,
        _RuntimeBucket.EXTENDED: 0.12,
        _RuntimeBucket.LENGTHY: 0.05,
        _RuntimeBucket.EPIC: 0.03,
    }

    def _baseline(self, key: _K) -> float:
        return self._BASELINE_DISTRIBUTION[key]
