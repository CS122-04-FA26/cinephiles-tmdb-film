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


class CastStatistic(DecayedStatistic[str]):
    _DEFAULT_TITLE: str = "Favorite Cast Member"
    _SUBJECT_NAME: str = "cast"  # subject type (e.g. actor, actress, cast)
    _GENDER_KEY: str = "gender"
    _PARTITION: str = "-"

    _DEFAULT_MIN_SAMPLES: int = 12
    _DEFAULT_DOMINANCE_THRESHOLD: float = 0.08  # Total sample% share the 1st place key must have for convergence
    _DEFAULT_SEPARATION_THRESHOLD: float = 0.025  # Total sample% gap 1st & 2nd place keys must have for convergence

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

    def _filter(self, cast: Iterable[Mapping[str, JSO]]) -> Iterable[Mapping[str, JSO]]:
        return cast  # CastStatistic accepts all cast members

    def _elements(self, movie: Movie) -> Optional[Iterable[str]]:
        cast: Iterable[Mapping[str, JSO]] = self._filter(movie.credits["cast"])
        # It's extremely common for cast members to have identical names.
        # Therefore, we can append their unique ID numbers temporarily.
        return (f'{c["name"]}{self._PARTITION}{c["id"]}' for c in cast)

    def _format_message(self, converged_key: str) -> str:
        prefix, _, suffix = converged_key.rpartition(self._PARTITION)  # separate name & ID
        if not prefix: prefix = suffix  # should be impossible, but just
        return f"Your favorite {self._SUBJECT_NAME} tends to be {prefix}"


class ActressStatistic(CastStatistic):
    _DEFAULT_TITLE: str = "Favorite Actress"
    _SUBJECT_NAME: str = "actress"
    _DEFAULT_MAX_ELEMENTS = 6  # number of women in leading roles is moderately lower

    def _filter(self, cast: Iterable[Mapping[str, JSO]]) -> Iterable[Mapping[str, JSO]]:
        return (c for c in cast if c[self._GENDER_KEY] == 1)  # TMDB: 1 = female


class ActorStatistic(CastStatistic):
    _DEFAULT_TITLE: str = "Favorite Actor"
    _SUBJECT_NAME: str = "actor"
    _DEFAULT_MAX_ELEMENTS = 8  # number of men in leading roles is moderately higher

    def _filter(self, cast: Iterable[Mapping[str, JSO]]) -> Iterable[Mapping[str, Any]]:
        return (c for c in cast if c[self._GENDER_KEY] == 2)  # TMDB: 2 = male
