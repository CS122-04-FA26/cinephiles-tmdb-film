"""
Project: cinephiles-tmdb-film
File: favorites.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-05
"""

from __future__ import annotations

import json

from functools import cached_property
from typing import Optional, Any, Iterator
from pathlib import Path
from threading import Lock as Mutex

from cinephiles_tmdb_film.utils.constants import Project


class FavoritesRepository:
    _DEFAULT_FILE_STEM: str = "user_favorites"
    _REPOSITORY_JSON_EXT: str = ".json"
    _REPOSITORY_TEMP_EXT: str = ".temp"
    _INIT_FLAG: str = "_initialized"

    # Ancient-style of making a singleton
    _lock: Mutex = Mutex()
    _instance: Optional[FavoritesRepository] = None

    def __new__(cls, *args, **kwargs) -> FavoritesRepository:
        if cls._instance is None:  # we don't ever want multiple instances of this class
            with cls._lock:  # so we need to use a mutex to ensure we're the only caller
                if cls._instance is None:  # race condition guard
                    cls._instance = super().__new__(cls)  # super needed here to avoid stack overflow
        return cls._instance

    def __init__(self, file_stem: Optional[str] = None) -> None:
        """
        :param file_stem: (Optional) File stem (without extension) of the repository file
        """
        # __init__ is called on every __new__, even if __new__ does not create a new instance.
        # Therefore, we must protect its members from being constantly overwritten, via a flag.
        if getattr(self, self._INIT_FLAG, False):  return
        setattr(self, self._INIT_FLAG, True)
        if file_stem is None: file_stem = self._DEFAULT_FILE_STEM
        self.__json_path: Path = (Project.storage_root() / file_stem).with_suffix(self._REPOSITORY_JSON_EXT)
        self.__temp_path: Path = (Project.storage_root() / file_stem).with_suffix(self._REPOSITORY_TEMP_EXT)

    def add(self, movie_id: int) -> None:
        """
        Adds a favorite movie to the repository, automatically saving on each new element

        :param movie_id: Unique TMDB ID corresponding to the movie
        """
        with self._lock:  # we might as well re-use the mutex to establish thread safety
            if movie_id not in self._movie_ids:
                self._movie_ids.add(movie_id)
                self._save()  # save on each modification

    def remove(self, movie_id: int) -> bool:
        """
        Removes a favorite movie from the repository, automatically saving on removal

        :param movie_id: Unique TMDB ID corresponding to the movie
        :return: True if the movie was removed
        """
        with self._lock:
            if movie_id not in self._movie_ids: return False
            self._movie_ids.remove(movie_id)
            self._save()  # save on each modification
        return True

    def _save(self) -> None:  # saves the file to the storage medium
        self.__temp_path.write_text(json.dumps(list(self._movie_ids)))
        self.__temp_path.replace(self.__json_path)

    @property
    def path(self) -> Path:
        """
        :return: Absolute path to the repository file
        """
        return self.__json_path

    @cached_property
    def _movie_ids(self) -> set[int]:  # set of movies which the user confirms they like
        if self.__json_path.exists():
            try:
                data: Any = json.loads(self.__json_path.read_text())
                if isinstance(data, list):  # check for tampered data
                    return { e for e in data if type(e) is int }
            except json.JSONDecodeError: pass  # check malformed json
        return set()

    # -------- Dunders -------- #

    def __contains__(self, item: Any) -> bool: return item in self._movie_ids
    def __iter__(self) -> Iterator[int]: return self._movie_ids.__iter__()
    def __len__(self) -> int: return len(self._movie_ids)
    def __bool__(self) -> bool: return bool(self._movie_ids)
