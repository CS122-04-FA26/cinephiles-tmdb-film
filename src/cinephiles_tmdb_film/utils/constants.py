"""
Project: cinephiles-tmdb-film
File: constants.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-24
"""

import sys

from typing import Final
from functools import cache
from pathlib import Path
from secrets import randbits
from platformdirs import PlatformDirs
from datetime import datetime

CURRENT_DATE: Final[datetime] = datetime.now()

# -------- App Logic Config -------- #
# SEED: int = 4123211522  # comment-out this line to use a random seed instead
MINIMUM_VOTE_FLOOR: int = 200  # number of TMDB votes movies must have to appear on feed

DEBUG_MODE: bool = True  # some minor print statements across the program, in reality this would be a logger()

# -------- GUI Configuration -------- #
WINDOW_WIDTH: int = 1320
WINDOW_HEIGHT: int = 740
STAGE_MARGINS: int = 12
MOVIE_BATCH_SIZE: int = 18

if "SEED" not in globals():
    SEED: int = randbits(64)  # backup in case seed not defined
    print(f"Utilizing random seed: {SEED}")

type JSO = dict[str, Any]  # JSO => JSON Object


class Project:
    NAME: Final[str] = "cinephiles-tmdb-film"

    __RES_ROOT_LANDMARKS: tuple[str, ...] = (  # files which are signs of the root folder
        "pyproject.toml", "requirements.txt", "LICENSE", "setup.py", "setup.cfg")
    __APP_FROZEN_ATTR: str = "frozen"

    def __new__(cls): raise TypeError("cannot instantiate abstract class")  # defense

    @classmethod
    @cache
    def resource_root(cls) -> Path:  # TODO: This may be a problem when bundled into a frozen exe, etc
        """
        :return: Pathlib instance in which source directory root lives in
        """
        if getattr(sys, cls.__APP_FROZEN_ATTR, False):  # check if program is being run from an exe
            return Path(sys.executable).resolve().parent
        for parent in Path(__file__).parents:
            if any((parent / lm).exists() for lm in cls.__RES_ROOT_LANDMARKS):
                return parent  # folder is almost certainly the project root
        raise FileNotFoundError("project root could not be found")

    @classmethod
    @cache
    def storage_root(cls) -> Path:
        """
        :return: Pathlib instance in which holds persistent mutable storage for the application
        """
        path: Path = PlatformDirs(cls.NAME, appauthor = False).user_data_path  # param avoids nested folders
        path.mkdir(parents = True, exist_ok = True)
        return path

    @classmethod
    @cache
    def cache_root(cls) -> Path:
        """
        :return: Pathlib instance in which holds temporary mutable storage for the application
        """
        path: Path = PlatformDirs(cls.NAME, appauthor = False).user_cache_path  # param avoids nested folders
        path.mkdir(parents = True, exist_ok = True)
        return path
