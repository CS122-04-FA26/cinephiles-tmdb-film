"""
Project: cinephiles-tmdb-film
File: favorites_manager.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-12
"""

from typing import Mapping, Any, Iterator

from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.database.favorites import FavoritesRepository
from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.entities.cast_stat import ActorStatistic, ActressStatistic
from cinephiles_tmdb_film.models.statistics.entities.director_stat import DirectorStatistic
from cinephiles_tmdb_film.models.statistics.metrics.era_stat import EraStatistic
from cinephiles_tmdb_film.models.statistics.metrics.genre_stat import GenreStatistic
from cinephiles_tmdb_film.models.statistics.metrics.rating_stat import RatingStatistic
from cinephiles_tmdb_film.models.statistics.metrics.runtime_stat import RuntimeStatistic
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic
from cinephiles_tmdb_film.utils.constants import JSO

_StatClass = type[BaseStatistic]
_StatRegistry = Mapping[_StatClass, BaseStatistic]


class FavoritesManager:
    def __init__(self, gateway: TMDBGateway) -> None:
        self.__favorites: FavoritesRepository = FavoritesRepository()
        self.__movies: set[Movie] = set()
        self.__gateway: TMDBGateway = gateway
        self.__stats: _StatRegistry = self.create_statistics()

    def load(self) -> None:
        """
        Loads and instantiates movies & statistics from the storage medium
        """
        if self.__movies: return  # protect against repeated calls
        for movie_id in self.__favorites:
            movie: Movie = self._movie_by_id(movie_id)
            self.__movies.add(movie)
            self._update_stats(movie)

    def add(self, movie: int | Movie) -> None:
        """
        Adds a movie to the user's favorites, updating statistics

        :param movie: Movie to be added, by ref or id
        """
        if isinstance(movie, int):
            if movie in self.__favorites: return
            self.__favorites.add(movie)
            movie = self._movie_by_id(movie)
        else:
            if movie in self.__movies: return
            self.__favorites.add(movie.id)
        self.__movies.add(movie)
        self._update_stats(movie)

    def remove(self, movie: int | Movie) -> bool:
        """
        Removes a movie from the user's favorites, re-calculating statistics

        :param movie: Movie to be removed, by ref or id
        :return: True, if the movie was removed
        """
        if isinstance(movie, int):
            if not self.__favorites.remove(movie): return False
            movie = self._movie_by_id(movie)
        else:
            if movie not in self.__movies: return False
            self.__favorites.remove(movie.id)
        self.__movies.remove(movie)
        # Deleting forces us to rebuild stats
        self.__stats = self.create_statistics()
        for m in self.__movies: self._update_stats(m)
        return True

    @staticmethod
    def create_statistics() -> _StatRegistry:
        """
        Note: modify the following statistics parameters to customize the program's configuration

        :return: map of all statistics, without inputs
        """
        return {
            ActorStatistic: ActorStatistic(),
            ActressStatistic: ActressStatistic(),
            DirectorStatistic: DirectorStatistic(),
            EraStatistic: EraStatistic(),
            GenreStatistic: GenreStatistic(),
            RatingStatistic: RatingStatistic(),
            RuntimeStatistic: RuntimeStatistic()
        }

    def _update_stats(self, movie: Movie) -> None:
        for stat in self.__stats.values():
            stat += movie

    def _movie_by_id(self, movie_id: int) -> Movie:  # TODO: possibly error check here
        jso: JSO = self.__gateway.get_movie_details(movie_id)
        return Movie.from_dict(jso)

    # -------- Dunders -------- #
    def __iter__(self) -> Iterator[Movie]: return self.__movies.__iter__()
    def __len__(self) -> int: return len(self.__movies)
    def __bool__(self) -> bool: return bool(self.__movies)

    def __contains__(self, item: Any) -> bool:
        if type(item) == int:
            return item in self.__favorites
        return item in self.__movies
