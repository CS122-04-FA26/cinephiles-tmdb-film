"""
Project: cinephiles-tmdb-film
File: film_tile.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-21
"""

from typing import Optional

from PySide6.QtCore import Qt, Signal, SignalInstance, QPoint
from PySide6.QtGui import QImage, QMouseEvent, QResizeEvent
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.ui.frames.poster import PosterLabel
from cinephiles_tmdb_film.ui.ui_helpers import *

_Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag


class MovieTile(QFrame):
    clicked: SignalInstance = Signal(object)  # Movie instance of which was clicked
    hovered: SignalInstance = Signal(object, object)  # Movie, QImage (full-size poster)
    hover_ended: SignalInstance = Signal()

    _TILE_FRAME_HANDLE: str = "Select-Tile"
    _TILE_POSTER_HANDLE: str = "Select-Tile-Poster"
    _TILE_CAPTION_HANDLE: str = "Select-Tile-Caption"
    _TILE_RELEASE_HANDLE: str = "Select-Tile-Release"

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        super().__init__(parent)
        self.setObjectName(self._TILE_FRAME_HANDLE)

        # Current movie display information
        self.__title: str = ""
        self.__movie: Optional[Movie] = None

        self.__poster: PosterLabel = widget(PosterLabel, self._TILE_POSTER_HANDLE)
        self.__caption: QLabel = self._make_caption()
        self.__release: QLabel = widget(QLabel, self._TILE_RELEASE_HANDLE)
        self.__release.setAlignment(_Alignment.AlignHCenter | _Alignment.AlignTop)

        layout: QVBoxLayout = box_layout(QVBoxLayout, self.__poster, self.__caption, self.__release,
                                         margins = square_margins(0), spacing = 5)
        layout.setStretchFactor(self.__poster, 1)  # the poster takes all space the text rows don't need
        self.setLayout(layout)

    def clear(self) -> None:
        """
        Erases the current move from the tile
        """
        self.__movie = None
        self.__title = ""
        self.__poster.set_image(None)
        self.__caption.clear()
        self.__release.clear()
        self.__caption.setToolTip("")
        self.unsetCursor()  # indicate the frame is no-longer clickable
        if self.underMouse(): self.hover_ended.emit()

    def set_card(self, movie: Movie, image: QImage) -> None:
        """
        Displays a movie on the tile

        :param movie: Movie to be displayed
        :param image: Unscaled movie poster
        """
        self.__movie = movie
        self.__title = movie.title
        self.__poster.set_image(image)
        self._sync_caption_elision(self.width())
        self.__caption.setToolTip(movie.title)
        self.__release.setText(self._format_movie_year(movie))
        self.setCursor(Qt.CursorShape.PointingHandCursor)  # indicate frame is clickable
        if self.underMouse(): self._emit_hover()  # card may be inserted actively underneath cursor

    def resizeEvent(self, event: QResizeEvent) -> None:  # override: fix image scaling to automatically fit bounds
        super().resizeEvent(event)
        self._sync_caption_elision(self.width())  # caption needs updates about sizing changes

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # override
        if (event.button() == Qt.MouseButton.LeftButton
                and self.isEnabled() and self.__movie is not None
                and self._clicked_content(event.position().toPoint())):
            self.clicked.emit(self.__movie)
        super().mouseReleaseEvent(event)

    def enterEvent(self, event: QEnterEvent) -> None:  # override
        super().enterEvent(event)
        self._emit_hover()

    def leaveEvent(self, event: QEvent) -> None:  # override
        super().leaveEvent(event)
        self.hover_ended.emit()

    def _emit_hover(self) -> None:  # fire event if movie present
        if self.__movie is not None and self.__poster.image is not None:
            self.hovered.emit(self.__movie, self.__poster.image)

    @staticmethod
    def _format_movie_year(movie: Movie) -> str:
        if not movie.release_date: return str()
        year: str = movie.release_date[:4]  # more robust year-mapper
        return year if year.isdigit() else str()

    def _clicked_content(self, position: QPoint) -> bool:  # check user actually clicked on an element
        for element in (self.__poster, self.__caption, self.__release):
            if element.geometry().contains(position):
                return True
        return False

    def _sync_caption_elision(self, target_width: int) -> None:  # ensure title text cannot escape its bounding box
        elided: str = self.__caption.fontMetrics().elidedText(
            self.__title, Qt.TextElideMode.ElideRight, max(0, target_width))
        if elided != self.__caption.text():
            self.__caption.setText(elided)

    @classmethod
    def _make_caption(cls) -> QLabel:
        label: QLabel = widget(QLabel, cls._TILE_CAPTION_HANDLE)
        label.setAlignment(_Alignment.AlignHCenter | _Alignment.AlignTop)
        label.setWordWrap(False)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        return label
