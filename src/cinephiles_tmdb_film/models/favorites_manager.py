"""
Project: cinephiles-tmdb-film
File: favorites_manager.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-12
"""

from typing import Mapping, Iterator, Optional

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

type _StatClass = type[BaseStatistic]
type _StatRegistry = Mapping[_StatClass, BaseStatistic]


class _MovieMap(dict[int, Movie]):
    def __init__(self, gateway: TMDBGateway) -> None:
        super().__init__()
        self.__gateway: TMDBGateway = gateway

    def __missing__(self, key: int) -> Movie:  # requests any movie we don't know about
        movie: Movie = Movie.from_dict(self.__gateway.get_movie_details(key))
        self[key] = movie
        return movie


class FavoritesManager:
    # Note: This class should live on the worker thread,
    # as it is prone to constant throttling from the API.

    def __init__(self, gateway: TMDBGateway) -> None:
        """
        :param gateway: Gateway instance for requests
        """
        self.__favorites: FavoritesRepository = FavoritesRepository()
        self.__map: _MovieMap = _MovieMap(gateway)
        self.__stats: _StatRegistry = self.create_statistics()
        for movie_id in self.__favorites:
            self._update_stats(self.__map[movie_id])

    def add(self, movie: int | Movie) -> None:
        """
        Adds a movie to the user's favorites, updating statistics

        :param movie: Movie to be added, by ref or id
        """
        if isinstance(movie, int):
            if movie in self.__favorites: return
            self.__favorites.add(movie)
            self._update_stats(self.__map[movie])
        else:
            if movie.id in self.__favorites: return
            self.__favorites.add(movie.id)
            self.__map[movie.id] = movie
            self._update_stats(movie)

    def remove(self, movie: int | Movie) -> bool:
        """
        Removes a movie from the user's favorites, re-calculating statistics

        :param movie: Movie to be removed, by ref or id
        :return: True, if the movie was removed
        """
        if isinstance(movie, Movie): movie = movie.id
        if not self.__favorites.remove(movie): return False
        self.__stats = self.create_statistics()
        for movie_id in self.__favorites:  # Deleting forces us to rebuild stats
            self._update_stats(self.__map[movie_id])
        return True

    def get_messages(self) -> tuple[tuple[_StatClass, str, Optional[str]], ...]:
        """
        Retrieves the current evaluation messages of the statistics

        Returned elements will always be of the form:
        (StatisticType, StatisticTitle, StatisticMessage)
        * where StatisticMessage can be None, if said statistic did not converge

        :return: Current evaluation messages of the statistics
        """
        return tuple((k, v.title, v.get_message()) for k, v in self.__stats.items())

    @staticmethod
    def create_statistics() -> _StatRegistry:
        """
        Note: modify the following statistics parameters to customize the program's configuration

        :return: map of all statistics, without inputs
        """
        return {  # order here dictates order on the GUI
            ActorStatistic: ActorStatistic(),
            ActressStatistic: ActressStatistic(),
            DirectorStatistic: DirectorStatistic(),
            GenreStatistic: GenreStatistic(),
            EraStatistic: EraStatistic(),
            RuntimeStatistic: RuntimeStatistic(),
            RatingStatistic: RatingStatistic()
        }

    def _update_stats(self, movie: Movie) -> None:
        for stat in self.__stats.values(): stat += movie

    # -------- Dunders -------- #
    def __iter__(self) -> Iterator[Movie]:
        return (self.__map[e] for e in self.__favorites)
    def __len__(self) -> int: return len(self.__favorites)
    def __bool__(self) -> bool: return bool(self.__favorites)

    def __contains__(self, item: int | Movie) -> bool:
        if type(item) == int:
            return item in self.__favorites
        return item.id in self.__favorites
