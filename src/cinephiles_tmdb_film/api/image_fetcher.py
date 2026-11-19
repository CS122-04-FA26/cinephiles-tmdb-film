"""
Project: cinephiles-tmdb-film
File: image_fetcher.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from requests import Response, Session
from enum import StrEnum
from typing import Optional

from PySide6.QtGui import QImage


class PosterSize(StrEnum):
    ICON = "w92"
    THUMBNAIL = "w154"
    SMALL = "w185"
    MEDIUM = "w342"
    LARGE = "w500"
    XLARGE = "w780"
    ORIGINAL = "original"


class TMDBImageFetcher:
    _TMDB_POSTER_BASE: str = "https://image.tmdb.org/t/p"

    def __init__(self) -> None:
        self.__session: Session = Session()

    def fetch_poster_image(self, path: str, size: PosterSize) -> Optional[QImage]:
        url: str = f"{self._TMDB_POSTER_BASE}/{size}/{path.lstrip('/')}"
        try:
            response: Response = self.__session.get(url, timeout=10)
            response.raise_for_status()
            image: QImage = QImage.fromData(response.content)
            if image.isNull():
                raise ValueError("invalid image data from TMDB API")
            return image
        except Exception as e:
            print(f"image request ('{url}') was unsuccessful: {e}")
        return None

    def close(self) -> None:
        """
        Closes the image requesting session
        """
        self.__session.close()
