"""
Project: cinephiles-tmdb-film
File: era_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

from __future__ import annotations

import math

from functools import cache, cached_property
from typing import Optional, Mapping

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BucketEnum, BucketedStatistic
from cinephiles_tmdb_film.utils.constants import CURRENT_DATE
from cinephiles_tmdb_film.utils.util import percentage, datestr_to_year


class _EraBucket(BucketEnum):
    SILENT = (1888, "Silent")
    GOLDEN_AGE = (1930, "Golden")
    NEW_AGE_HOLLYWOOD = (1960, "New Age Hollywood")
    BLOCKBUSTER = (1980, "Blockbuster")
    DIGITAL = (2000, "Digital")
    CONTEMPORARY = (2015, "Contemporary")

    @cached_property
    def center(self) -> float:
        """
        :return: Centerpoint year of the era
        """
        members: list[_EraBucket] = list(_EraBucket)
        index: int = members.index(self) + 1
        if index >= len(members):
            upper: int = CURRENT_DATE.year
        else: upper: int = int(members[index].lower_bound)
        return (self.lower_bound + upper) / 2


class EraStatistic(BucketedStatistic[_EraBucket]):
    _DEFAULT_TITLE: str = "Preferred Cinematic Era"
    _DEFAULT_MIN_SAMPLES: int = 8
    _DEFAULT_DOMINANCE_THRESHOLD: float = percentage(25)  # Total weight% winning genre must have
    _DEFAULT_SEPARATION_THRESHOLD: float = percentage(5)  # Total weight% gap between 1st & 2nd place

    def __init__(self, title: Optional[str] = None, min_samples: Optional[int] = None,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None) -> None:
        """
        :param title: (Optional) Subject name of what the statistic is measuring
        :param min_samples: (Optional) Sample size which must be met or exceeded before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        """
        super().__init__(self._DEFAULT_TITLE if title is None else title,
                         self._DEFAULT_MIN_SAMPLES if min_samples is None else min_samples, _EraBucket,
                         self._DEFAULT_DOMINANCE_THRESHOLD if dominance_thresh is None else dominance_thresh,
                         self._DEFAULT_SEPARATION_THRESHOLD if separation_thresh is None else separation_thresh)

    def _value(self, movie: Movie) -> Optional[float]:  # not used in this case, since we're overriding weights
        return datestr_to_year(movie.release_date)

    def _format_message(self, converged_key: _EraBucket) -> str:
        return f"You tend to prefer {converged_key.display_name}-era films"

    # -------- Statistical Analysis -------- #

    # This section is considerably important
    # If we just bucket each film, there will be massive recency biases, simply because
    # the majority of films modern people see are from our own respective eras. Therefore,
    # in order to be fair, we must tax each bucket by how distant their year is from today.

    _STEEPNESS: float = 25.0  # steepness - how steep the graph's flex is
    _GRAPH_PADDING: float = percentage(5)  # minimum floor & ceiling% weight tax
    _INFLECTION: float = percentage(65)  # inflection - centerpoint where graph flexes

    def _weights(self, movie: Movie) -> Optional[Mapping[_EraBucket, float]]:
        year: Optional[int] = datestr_to_year(movie.release_date)
        if year is None: return None
        bucket: Optional[_EraBucket] = self._classify(year)  # find the appropriate bucket
        if bucket is None: return None
        return { bucket: 1 / self._calculate_inverse_scalar(year) }

    @classmethod
    @cache
    def _calculate_inverse_scalar(cls, year: int) -> float:
        """
        Calculates a weighting factor based on the release year of a movie.

        Movies from the current year will yield almost no weight.
        Movies from the early 20th century will yield considerable weight.
        The weight's reciprocal is to be multiplied with the base score.

        Mathematical Expression:
                   1 - 2p
        p + -------------------------
                     -k ( x - v)
                1 + e^

        where k=STEEPNESS, p=PADDING, v=INFLECTION
        """
        domain_a: float = _EraBucket.SILENT.lower_bound
        domain_b: float = CURRENT_DATE.year
        # Normalize the year to [0.0, 1.0] to make it easier to use
        normalized_year: float = (year - domain_a) / (domain_b - domain_a)
        return cls._GRAPH_PADDING + ((1 - 2 * cls._GRAPH_PADDING)
                                     / (1 + math.exp(-cls._STEEPNESS * (normalized_year - cls._INFLECTION))))
