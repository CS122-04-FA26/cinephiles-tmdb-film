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

from PySide6.QtGui import QImage

from cinephiles_tmdb_film.api.image_fetcher import TMDBImageFetcher
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.feed.discovery import DiscoveryPool
from cinephiles_tmdb_film.models.favorites_manager import FavoritesManager
from cinephiles_tmdb_film.models.data_model import Movie

type MovieCard = tuple[Movie, QImage]


class MovieFeed:
    _FEED_BATCH_SIZE: int = 8  # amount of movie cards to be fed to callers
    _FEED_NUM_BATCHES: int = 4  # total number of batches we can have prepared

    def __init__(self, client: TMDBClient) -> None:
        self.__client: TMDBClient = client
        self.__gateway: TMDBGateway = TMDBGateway(client)
        self.__fetcher: TMDBImageFetcher = TMDBImageFetcher()
        self.__favorites: FavoritesManager = FavoritesManager(self.__gateway)
        self.__discovery: DiscoveryPool = DiscoveryPool(self.__gateway, self.__favorites)
        self.__cards: deque[MovieCard] = deque()
        self.__capacity: int = self._FEED_BATCH_SIZE * self._FEED_NUM_BATCHES
        self.__banned: set[int] = set()  # unlikely this is needed, for problematic films

    def step(self) -> None:
        """
        :return: Requests & hydrates one element of the queue from TMDB API
        """
        if self.full: return
        movie: Movie = self._generate_random_movie()

    def close(self) -> None:
        self.__fetcher.close()
        self.__gateway.close()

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
