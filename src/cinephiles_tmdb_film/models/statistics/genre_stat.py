"""
Project: cinephiles-tmdb-film
File: genre_stat.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-10
"""

from typing import Optional, Mapping, Iterable

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import CountingStatistic


class GenreStatistic(CountingStatistic[str]):
    _MIN_SAMPLES: int = 5

    # These values play an important role in GenreStatistic in particular
    # Movies have many, many genres attributed to them. It's nearly effectively
    # impossible to determine which, if any, are the movie's "true" defining genre.
    # Therefore, we have to assume all attached genres are equal. This flattens out
    # the genre bar graph and makes it very difficult to select a set's favorite genre.

    _DOMINANCE_THRESHOLD: float = 0.18  # Total sample% share the 1st place key must have for convergence
    _SEPARATION_THRESHOLD: float = 0.06  # Total sample% gap 1st & 2nd place keys must have for convergence
    _GENRE_EXP_DECAY_RATE: float = 0.5  # Exponential decay rate of movie genre score strictly by order

    def __init__(self) -> None:
        super().__init__(self._MIN_SAMPLES, self._DOMINANCE_THRESHOLD, self._SEPARATION_THRESHOLD)

    def _weights(self, movie: Movie) -> Optional[Mapping[str, float]]:
        if not movie.genres: return None  # movie has no attached genres, ignore
        return self._weights_by_genre(jso["name"] for jso in movie.genres)

    @classmethod
    def _weights_by_genre(cls, genres: Iterable[str]) -> dict[str, float]:
        # On TMDB, genres appear to be sorted by significance to the film.
        # With this in mind, we can use exponential decay to reduce the weights
        # of latter genres, while increasing the weight of frontrunner genres.
        unique_genres: list[str] = list(dict.fromkeys(genres))
        num_genres: int = len(unique_genres)
        raw_weights: list[float] = [ cls._GENRE_EXP_DECAY_RATE ** i for i in range(num_genres) ]
        total_weight: float = sum(raw_weights)
        return { e: raw_weights[i] / total_weight for i, e in enumerate(unique_genres) }

    def _format_message(self, converged_key: str) -> str:
        return f"You tend to prefer {converged_key} films"
