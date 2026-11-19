"""
Project: cinephiles-tmdb-film
File: feed.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-18
"""

from collections import deque
from typing import Optional, Mapping

from PySide6.QtGui import QImage

from cinephiles_tmdb_film.api.image_fetcher import TMDBImageFetcher, PosterSize
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.feed.discovery import DiscoveryPool
from cinephiles_tmdb_film.models.favorites_manager import FavoritesManager
from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic
from cinephiles_tmdb_film.models.statistics.entities.cast_stat import ActorStatistic, ActressStatistic
from cinephiles_tmdb_film.models.statistics.entities.director_stat import DirectorStatistic
from cinephiles_tmdb_film.models.statistics.metrics.era_stat import EraStatistic
from cinephiles_tmdb_film.models.statistics.metrics.genre_stat import GenreStatistic
from cinephiles_tmdb_film.models.statistics.metrics.rating_stat import RatingStatistic
from cinephiles_tmdb_film.models.statistics.metrics.runtime_stat import RuntimeStatistic

type MovieCard = tuple[Movie, QImage]


class MovieFeed:
    _FEED_BATCH_SIZE: int = 8  # amount of movie cards to be fed to callers
    _FEED_NUM_BATCHES: int = 4  # total number of batches we can have prepared

    def __init__(self, client: TMDBClient) -> None:
        self.__gateway: TMDBGateway = TMDBGateway(client)
        self.__fetcher: TMDBImageFetcher = TMDBImageFetcher()
        self.__favorites: FavoritesManager = FavoritesManager(self.__gateway)
        self.__discovery: DiscoveryPool = DiscoveryPool(self.__gateway, self.__favorites)
        self.__cards: deque[MovieCard] = deque()
        self.__capacity: int = self._FEED_BATCH_SIZE * self._FEED_NUM_BATCHES
        self.__banned: set[int] = set()  # unlikely this is needed, for problematic films

    def step(self) -> None:
        """
        Populates & hydrates a movie into the feed, preparing it for the next batch

        Step should be called regularly, in order to continuously populate the feed.
        """
        if self.full: return
        while True:
            movie: Movie = self._generate_random_movie()
            image: Optional[QImage] = self.__fetcher.fetch_poster_image(
                movie.poster_path, PosterSize.LARGE)
            if image is not None:
                self.__cards.append((movie, image)); return  # movie card is ready-to-go
            else: self.__banned.add(movie.id)  # failed images should be very rare

    def take_batch(self) -> tuple[MovieCard, ...]:
        """
        Retrieves a batch of eight films, ready to be displayed to the user

        Batched movies are guaranteed not to be on the user's favorites or seen recently.
        This method must not be called before `has_batch` certifies the batch as ready.
        To prepare each batch quickly, step() should be called as often as possible.

        :return: Batch of movie instances and their posters
        """
        if not self.has_batch:
            raise RuntimeError(f"insufficient prepared movies for batch request:"
                               f" {len(self.__cards)}/{self._FEED_BATCH_SIZE}")
        return tuple(self.__cards.popleft() for _ in range(self._FEED_BATCH_SIZE))

    def favorite(self, movie: Movie | int) -> bool:
        """
        Adds or removes a movie to the favorites, depending on state

        :param movie: Movie to be added or removed
        :return: True if the movie was added
        """
        if movie in self.__favorites:
            self.__favorites.remove(movie)
            return False
        else:
            self.__favorites.add(movie)
            return True

    def close(self) -> None:
        """
        Closes open image connection & databases
        """
        self.__fetcher.close()
        self.__gateway.close()

    @property
    def statistics(self) -> tuple[tuple[str, str], ...]:
        """
        :return: Consistently-ordered tuple of (Stat Title, Stat Message), filtered non-None
        """
        stats: Mapping[type[BaseStatistic], Optional[str]] = self.__favorites.get_messages()
        return tuple((s, message)
            for t, s in self._STATISTIC_ADAPTER.items()
            if (message := stats[t]) is not None)

    @property
    def favorites(self) -> tuple[Movie, ...]:
        """
        :return: Tuple of current favorite movies
        """
        return tuple(e for e in self.__favorites)

    @property
    def has_batch(self) -> bool:
        """
        :return: True if the feed has enough movie cards to distribute a batch
        """
        return len(self.__cards) >= self._FEED_BATCH_SIZE

    @property
    def full(self) -> bool:
        """
        :return: True if the feed cannot request & populate new movie cards
        """
        return len(self.__cards) >= self.__capacity

    def _generate_random_movie(self) -> Movie:
        while True:
            movie_id: int = self.__discovery.drip()
            if movie_id not in self.__banned:
                # note: this may need to be error-protected somehow -- undefined behavior on missing data
                movie: Movie = Movie.from_dict(self.__gateway.get_movie_details(movie_id))
                if getattr(movie, "poster_path", None):
                    return movie
                # e.g. movie poster is not present, None, "", (), {}, False etc
                self.__banned.add(movie_id)

    _STATISTIC_ADAPTER: dict[type[BaseStatistic], str] = {  # BaseStatistic will provide this later on
        ActorStatistic: "Favorite Actor",
        ActressStatistic: "Favorite Actress",
        DirectorStatistic: "Favorite Director",
        GenreStatistic: "Preferred Genre",
        EraStatistic: "Preferred Cinema Era",
        RuntimeStatistic: "Preferred Film Length",
        RatingStatistic: "Critical Reception Alignment",
    }
