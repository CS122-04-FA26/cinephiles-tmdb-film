"""
Project: cinephiles-tmdb-film
File: tmdb_gateway.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-01
"""

from __future__ import annotations

import json

from typing import Optional
from pathlib import Path

from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.database.request_cache import RequestCache
from cinephiles_tmdb_film.utils.constants import Project, JSO, MINIMUM_VOTE_FLOOR


class TMDBGateway:
    _DEFAULT_CACHE_NAME: str = "requests.db"

    def __init__(self, client: TMDBClient, db_path: Optional[Path] = None) -> None:
        """
        :param client: TMDBClient instance, to handle raw API queries
        :param db_path: (Optional) Override database PATH (OS dependent, default: %LOCALAPPDATA%/<application>/cache)
        """
        self.__client: TMDBClient = client
        if db_path is None:  # default full patch
            db_path = Project.cache_root() / self._DEFAULT_CACHE_NAME
        elif db_path.is_dir():  # default filename
            db_path = db_path / self._DEFAULT_CACHE_NAME
        else: db_path.parent.mkdir(parents = True, exist_ok = True)  # ensure user path exists
        self.__cache: RequestCache = RequestCache(db_path)
        self.__db_path: Path = db_path

    @property
    def db_path(self) -> Path:
        """
        :return: Absolute path to the database file
        """
        return self.__db_path

    @staticmethod
    def _build_request(endpoint: str, params: Optional[JSO] = None) -> str:  # ensures param order
        if params is None: return endpoint
        # Parameter keys must be sorted, as hashes must remain consistent
        request_params: str = json.dumps(params, sort_keys = True)
        # For a minor speed gain, we would use sha265 hash here instead of RequestCache
        return f"{endpoint}?{request_params}"

    def _cached_query(self, endpoint: str, params: Optional[JSO] = None) -> JSO:
        request: str = self._build_request(endpoint, params)
        cached_payload: Optional[str] = self.__cache.get(request)
        if cached_payload is not None:
            return json.loads(cached_payload)  # convert json string back into an object
        payload: JSO = self.__client.query(endpoint, params)
        self.__cache.set(request, json.dumps(payload))
        return payload

    # -------- Public API Methods -------- #

    def get_movie_details(self, movie_id: int) -> JSO:
        """
        Endpoint Information: https://developer.themoviedb.org/reference/movie-details

        :param movie_id: TMDB unique movie ID
        :return: JSON instance payload
        """
        return self._cached_query(f"movie/{movie_id}", {
            "append_to_response": "credits,keywords"  # TMDB offers credits & keywords on this endpoint if we ask
        })

    def discover_movies(self, params: JSO) -> JSO:
        """
        Endpoint Information: https://developer.themoviedb.org/reference/discover-movie

        Note: Discover requests cannot be cached due to expansive request combinations

        :param params: API parameters passed to client
        :return: JSON instance payload
        """
        base_params: JSO = {
            "vote_count.gte": MINIMUM_VOTE_FLOOR,  # minimum vote floor, useful to discard trash
            "include_adult": False,
            "append_to_response": "credits,keywords"  # TMDB offers credits & keywords on this endpoint if we ask
        }
        return self.__client.query(f"discover/movie", base_params | params)

    # -------- Context Manager -------- #

    def close(self) -> None:
        """
        Closes the inner sqlite database connection

        Once closed, functionality cannot be performed through the same instance
        """
        if self.__cache: self.__cache.close()

    # Context Manager: allow use of `with` statement to close connection
    def __enter__(self) -> TMDBGateway: return self
    def __exit__(self, _, __, ___) -> None: self.__cache.close()