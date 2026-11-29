"""
Project: cinephiles-tmdb-film
File: spotlight.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-22
"""

from typing import Optional, Callable

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.ui.frames.poster import PosterLabel
from cinephiles_tmdb_film.ui.ui_helpers import *
from cinephiles_tmdb_film.utils.util import datestr_to_year

_Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag


class SpotlightPanel(QFrame):
    _SPOTLIGHT_FRAME_HANDLE: str = "Spotlight"
    _SPOTLIGHT_POSTER_HANDLE: str = "Spotlight-Poster"
    _SPOTLIGHT_TITLE_HANDLE: str = "Spotlight-Title"
    _SPOTLIGHT_RATING_HANDLE: str = "Spotlight-Rating"
    _SPOTLIGHT_GENRES_HANDLE: str = "Spotlight-Genres"
    _SPOTLIGHT_OVERVIEW_HANDLE: str = "Spotlight-Overview"
    _SPOTLIGHT_EMPTY_HANDLE: str = "empty"

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        super().__init__(parent)
        self.setObjectName(self._SPOTLIGHT_FRAME_HANDLE)
        self.__poster: PosterLabel = widget(PosterLabel, self._SPOTLIGHT_POSTER_HANDLE)
        self.__title: QLabel = self._make_label(self._SPOTLIGHT_TITLE_HANDLE,
                                                wrap = True, h_align = _Alignment.AlignHCenter)
        self.__rating: QLabel = self._make_label(self._SPOTLIGHT_RATING_HANDLE, h_align = _Alignment.AlignHCenter)
        self.__genres: QLabel = self._make_label(self._SPOTLIGHT_GENRES_HANDLE, wrap = True)
        self.__overview: QLabel = self._make_label(self._SPOTLIGHT_OVERVIEW_HANDLE, wrap = True)
        # A wrapped label's height depends on its width; Ignored stops it from forcing the frame taller
        self.__overview.setSizePolicy(SizePolicy.Preferred, SizePolicy.Ignored)

        layout: QVBoxLayout = box_layout(QVBoxLayout, self.__poster, self.__title,
                                         self.__rating, self.__genres, self.__overview,
                                         margins = square_margins(16), spacing = 8)
        layout.setStretchFactor(self.__poster, 10)  # ensure poster has the majority of space taken
        layout.setStretchFactor(self.__overview, 2)  # description has next largest
        self.setLayout(layout)

    @Slot(object, object)
    def target(self, movie: Movie, image: QImage) -> None:
        """
        :param movie: Movie to be put on the spotlight frame
        :param image: Image to be put on the spotlight frame
        """
        self.__poster.set_image(image)
        labels: tuple[QLabel, ...] = (self.__title, self.__rating, self.__genres, self.__overview)
        methods: tuple[Callable[[Movie], str], ...] = \
            (self._title_text, self._rating_text, self._genres_text, self._overview_text)
        for label, method in zip(labels, methods):
            self._set_text(label, method(movie))

    @Slot()
    def clear(self) -> None:
        """
        Clears the spotlight of movie data
        """
        self.__poster.set_image(None)  # remove the current image
        for label in (self.__title, self.__rating, self.__genres, self.__overview):
            self._set_text(label, "")

    @staticmethod
    def _title_text(movie: Movie) -> str:
        year: Optional[int] = datestr_to_year(movie.release_date)
        if not year: return movie.title
        return f"{movie.title} ({year})"

    @staticmethod
    def _rating_text(movie: Movie) -> str:  # we have a filter on vote count, so this is guaranteed safe
        return f"{movie.vote_average:.1f} / 10  ({movie.vote_count:,} votes)"  # thousands seperator

    @staticmethod
    def _genres_text(movie: Movie) -> str:  # comma separated list of genres
        return ", ".join(set(g["name"] for g in movie.genres if g.get("name")))

    @classmethod
    def _overview_text(cls, movie: Movie) -> str:  # we might need a max char length, unsure
        return movie.overview.strip() if movie.overview else str()

    @classmethod
    def _make_label(cls, handle: str, wrap: bool = False, h_align: _Alignment = _Alignment.AlignLeft) -> QLabel:
        label: QLabel = widget(QLabel, handle)
        label.setProperty(cls._SPOTLIGHT_EMPTY_HANDLE, True)
        label.setWordWrap(wrap)
        label.setAlignment(h_align | _Alignment.AlignTop)
        return label

    @classmethod
    def _set_text(cls, label: QLabel, text: str) -> None:
        label.setText(text)
        label.setProperty(cls._SPOTLIGHT_EMPTY_HANDLE, not text)  # allow QSS to see when text is empty
        label.style().unpolish(label)  # force QSS stylesheets to refresh on GUI
        label.style().polish(label)
