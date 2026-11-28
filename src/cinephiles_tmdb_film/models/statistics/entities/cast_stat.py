"""
Project: cinephiles-tmdb-film
File: cast_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-11
"""

from typing import Optional, Iterable, Mapping

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import DecayedStatistic
from cinephiles_tmdb_film.utils.constants import JSO
from cinephiles_tmdb_film.utils.util import percentage


class CastStatistic(DecayedStatistic[str]):
    _DEFAULT_TITLE: str = "Favorite Cast Member"
    _SUBJECT_NAME: str = "cast"  # subject type (e.g. actor, actress, cast)
    _GENDER_KEY: str = "gender"
    _PARTITION: str = "-"

    _DEFAULT_MIN_SAMPLES: int = 12
    _DEFAULT_DOMINANCE_THRESHOLD: float = percentage(1.5)  # Total weight% winning cast member must have
    _DEFAULT_SEPARATION_THRESHOLD: float = percentage(0.1)  # Total weight% gap between 1st & 2nd place

    # On TMDB, film casts appear to be sorted by significance to the film.
    # With this in mind, we can use exponential decay to reduce the weights
    # of latter cast members, while increasing the weight of frontrunners.
    _DEFAULT_DECAY_FACTOR: float = 0.75
    _DEFAULT_MAX_ELEMENTS: int = 12

    def __init__(self, title: Optional[str] = None, min_samples: Optional[int] = None,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None,
                 decay_factor: Optional[float] = None, max_elements: Optional[int] = None) -> None:
        """
        :param title: (Optional) Subject name of what the statistic is measuring
        :param min_samples: (Optional) Sample size which must be met before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        :param decay_factor: (Optional) Exponential rate of decay of subsequent cast members
        :param max_elements: (Optional) Maximum number of cast members to be scored
        """
        super().__init__(self._DEFAULT_TITLE if title is None else title,
                         self._DEFAULT_MIN_SAMPLES if min_samples is None else min_samples,
                         self._DEFAULT_DOMINANCE_THRESHOLD if dominance_thresh is None else dominance_thresh,
                         self._DEFAULT_SEPARATION_THRESHOLD if separation_thresh is None else separation_thresh,
                         self._DEFAULT_DECAY_FACTOR if decay_factor is None else decay_factor,
                         self._DEFAULT_MAX_ELEMENTS if max_elements is None else max_elements)

    def _filter(self, cast_member: JSO) -> bool:  # False to ignore
        return True  # cast accepts all cast members

    def _elements(self, movie: Movie) -> Iterable[Optional[str]]:
        cast: list[JSO] = movie.credits["cast"]
        for member in cast:
            if self._filter(member):
                # It's extremely common for cast members to have identical names.
                # Therefore, we can append their unique ID numbers temporarily.
                yield f"{member['name']}{self._PARTITION}{member['id']}"
            else: yield None  # ignore this cast member while preserving order

    def _format_message(self, converged_key: str) -> str:
        prefix, _, suffix = converged_key.rpartition(self._PARTITION)  # separate name & ID
        if not prefix: prefix = suffix  # should be impossible
        return f"Your favorite {self._SUBJECT_NAME} tends to be {prefix}"


class ActressStatistic(CastStatistic):
    _DEFAULT_TITLE: str = "Favorite Actress"
    _SUBJECT_NAME: str = "actress"

    def _filter(self, cast_member: JSO) -> bool:
        return cast_member.get(self._GENDER_KEY) == 1


class ActorStatistic(CastStatistic):
    _DEFAULT_TITLE: str = "Favorite Actor"
    _SUBJECT_NAME: str = "actor"

    def _filter(self, cast_member: JSO) -> bool:
        return cast_member.get(self._GENDER_KEY) == 2
