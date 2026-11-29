"""
Project: cinephiles-tmdb-film
File: director_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-12
"""

from typing import Optional, Mapping

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import CountingStatistic, _K
from cinephiles_tmdb_film.utils.constants import JSO
from cinephiles_tmdb_film.utils.util import percentage


class DirectorStatistic(CountingStatistic[str]):
    # Directors are high cardinality. There are so many directors making so few films each.
    # This results in a massive spread of low values across the entire directing pool.
    # Finding convergence on sparse scores makes it challenging to pick a supreme one.
    _DEFAULT_TITLE: str = "Favorite Director"
    _DEFAULT_MIN_SAMPLES: int = 8
    _DEFAULT_DOMINANCE_THRESHOLD = percentage(2.5)  # Total weight% winning genre must have
    _DEFAULT_SEPARATION_THRESHOLD = percentage(1)  # Total weight% gap between 1st & 2nd place

    _DEFAULT_MIN_FILMS: int = 3


    def __init__(self, title: Optional[str] = None, min_samples: Optional[int] = None,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None,
                 min_films: Optional[int] = None) -> None:
        """
        :param title: (Optional) Subject name of what the statistic is measuring
        :param min_samples: (Optional) Sample size which must be met or exceeded before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        :param min_films: (Optional) Minimum number of films for the director to qualify for the statistic
        """
        super().__init__(self._DEFAULT_TITLE if title is None else title,
                         self._DEFAULT_MIN_SAMPLES if min_samples is None else min_samples,
                         self._DEFAULT_DOMINANCE_THRESHOLD if dominance_thresh is None else dominance_thresh,
                         self._DEFAULT_SEPARATION_THRESHOLD if separation_thresh is None else separation_thresh)
        if min_films is None: min_films = self._DEFAULT_MIN_FILMS
        elif min_films < 0: raise ValueError(f"director minimum film count must be non-negative: {min_films}")
        self.__min_films: int = min_films

    def _weights(self, movie: Movie) -> Optional[Mapping[str, float]]:
        crew: Optional[list[JSO]] = movie.credits.get("crew") if movie.credits else None
        if crew is None: return None  # missing data
        return {
            jso["name"]: 1 for jso in crew if jso["job"] == "Director"
        }

    def _proportions(self) -> Mapping[str, float]:
        shares: Mapping[str, float] = super()._proportions()
        # Reject directors who have made too few films
        return { k: p for k, p in shares.items() if self._counters[k] >= self.__min_films }

    def _format_message(self, converged_key: str) -> str:
        return f"You seem to favor films from director {converged_key}"
