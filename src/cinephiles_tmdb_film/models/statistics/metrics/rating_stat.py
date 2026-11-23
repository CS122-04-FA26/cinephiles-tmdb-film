"""
Project: cinephiles-tmdb-film
File: rating_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

from typing import Optional

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BucketedStatistic, BucketEnum, _K


class _RatingBucket(BucketEnum):
    OBSCURE = (1, "Obscure/Cult-Classic")
    MAINSTREAM = (6.6, "Mainstream Popular")
    ACCLAIMED = (7.4, "Critically Acclaimed")
    MASTERPIECE = (8.0, "Critical Masterpiece")


class RatingStatistic(BucketedStatistic[_RatingBucket]):
    _DEFAULT_MIN_SAMPLES: int = 6
    _DEFAULT_TITLE: str = "Critical Reception Alignment"
    _MIN_SCORE_COUNT: int = 250  # number of users required to rate the film in order for sample to count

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
                         _RatingBucket, dominance_thresh, separation_thresh)

    def _value(self, movie: Movie) -> Optional[float]:
        # Don't accept runtimes which don't meet a 'movie' standard
        if movie.vote_count < self._MIN_SCORE_COUNT: return None
        return movie.vote_average

    def _format_message(self, converged_key: _RatingBucket) -> str:
        return f"You tend to align with TMDB user ratings for {converged_key.display_name} films"
