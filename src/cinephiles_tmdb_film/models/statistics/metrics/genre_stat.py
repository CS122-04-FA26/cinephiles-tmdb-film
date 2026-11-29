"""
Project: cinephiles-tmdb-film
File: genre_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-10
"""

from typing import Optional, Iterable

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import DecayedStatistic
from cinephiles_tmdb_film.utils.util import percentage


class GenreStatistic(DecayedStatistic[str]):
    # On TMDB, genres appear to be sorted by significance to the film.
    # With this in mind, we can use exponential decay to reduce the weights
    # of latter genres, while increasing the weight of frontrunner genres.
    _DEFAULT_MIN_SAMPLES: int = 5
    _DEFAULT_TITLE: str = "Preferred Genre"

    # These values play an important role in GenreStatistic in particular
    # Movies have many, many genres attributed to them. It's nearly effectively
    # impossible to determine which, if any, are the movie's "true" defining genre.
    # Therefore, we have to assume all attached genres are equal. This flattens out
    # the genre bar graph and makes it very difficult to select a set's favorite genre.
    _DEFAULT_DOMINANCE_THRESHOLD: float = percentage(15)  # Total weight% winning genre must have
    _DEFAULT_SEPARATION_THRESHOLD: float = percentage(1)  # Total weight% gap between 1st & 2nd place
    _DEFAULT_DECAY_FACTOR = percentage(0.35)

    def __init__(self, title: Optional[str] = None, min_samples: Optional[int] = None,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None,
                 decay_factor: Optional[float] = None, max_elements: Optional[int] = None) -> None:
        """
        :param title: (Optional) Subject name of what the statistic is measuring
        :param min_samples: (Optional) Sample size which must be met before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        :param decay_factor: (Optional) Exponential rate of decay of subsequent genres
        :param max_elements: (Optional) Maximum number of genres to be scored
        """
        super().__init__(self._DEFAULT_TITLE if title is None else title,
                         self._DEFAULT_MIN_SAMPLES if min_samples is None else min_samples,
                         self._DEFAULT_DOMINANCE_THRESHOLD if dominance_thresh is None else dominance_thresh,
                         self._DEFAULT_SEPARATION_THRESHOLD if separation_thresh is None else separation_thresh,
                         self._DEFAULT_DECAY_FACTOR if decay_factor is None else decay_factor, max_elements)

    def _elements(self, movie: Movie) -> Optional[Iterable[str]]:
        return (g["name"] for g in movie.genres)

    def _format_message(self, converged_key: str) -> str:
        return f"You tend to prefer {converged_key} films"
