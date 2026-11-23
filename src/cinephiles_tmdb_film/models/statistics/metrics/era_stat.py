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
from datetime import datetime

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BucketEnum, BucketedStatistic
from cinephiles_tmdb_film.utils.constants import CURRENT_DATE


class _EraBucket(BucketEnum):
    SILENT = (1888, "Silent")
    GOLDEN_AGE = (1930, "Golden")
    NEW_AGE_HOLLYWOOD = (1960, "New Age Hollywood")
    BLOCKBUSTER = (1980, "Blockbuster")
    DIGITAL = (2000, "Digital")
    CONTEMPORARY = (2015, "Contemporary")


class EraStatistic(BucketedStatistic[_EraBucket]):
    _DEFAULT_MIN_SAMPLES: int = 8
    _DEFAULT_TITLE: str = "Preferred Cinematic Era"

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
                         _EraBucket, dominance_thresh, separation_thresh)

    def _value(self, movie: Movie) -> Optional[float]:
        try:
            year: int = datetime.strptime(movie.release_date, "%Y-%m-%d").year
            return year if year >= _EraBucket.SILENT.lower_bound else None  # invalid year
        except ValueError: return None  # invalid date format

    def _format_message(self, converged_key: _EraBucket) -> str:
        return f"You tend to prefer {converged_key.display_name}-era films"

    # -------- Statistical Analysis -------- #

    # This section is considerably important
    # If we just bucket each film, there will be massive recency biases, simply because
    # the majority of films modern people see are from our own respective eras. Therefore,
    # in order to be fair, we must tax each bucket by how distant their year is from today.

    _GRAPH_PADDING: float = 0.15  # minimum floor & ceiling for baseline distribution
    _INFLECTION: float = 0.6  # inflection - centerpoint where graph flexes
    _STEEPNESS: float = 10.0  # steepness - how steep the graph's flex is

    def _baseline(self, key: _EraBucket) -> float:
        return self._calculate_baseline_distribution(key)

    @classmethod
    @cache
    def _calculate_baseline_distribution(cls, bucket: _EraBucket) -> float:
        """
        Mathematical Expression:
                    1 - 2p
        p + -------------------------
                     -k ( x - v)
                1 + e^

        where k=STEEPNESS, p=PADDING, v=INFLECTION
        """
        domain_a: float = _EraBucket.SILENT.lower_bound
        domain_b: float = CURRENT_DATE.year
        era_end: float = domain_b if bucket == _EraBucket.CONTEMPORARY else bucket.lower_bound
        era_center: float = (bucket.lower_bound + era_end) / 2
        # Normalize the year to [0.0, 1.0] to make it easier to use
        normalized_year: float = (era_center - domain_a) / (domain_b - domain_a)
        return cls._GRAPH_PADDING + ((1 - 2 * cls._GRAPH_PADDING)
                                     / (1 + math.e ** (-cls._STEEPNESS * (normalized_year - cls._INFLECTION))))
