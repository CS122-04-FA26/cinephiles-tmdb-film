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
from datetime import datetime

from PySide6.QtCore import Qt, Signal, SignalInstance, QSize, QPoint
from PySide6.QtGui import QImage, QMouseEvent, QPixmap, QResizeEvent
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QSizePolicy

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.ui.ui_helpers import *

_Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag


class MovieTile(QFrame):
    clicked: SignalInstance = Signal(object)  # Movie instance of which was clicked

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
        self.__image: Optional[QImage] = None
        self.__size: Optional[QSize] = None

        self.__poster: QLabel = widget(QLabel, self._TILE_POSTER_HANDLE)  # labels are used for images as well
        self.__poster.setAlignment(_Alignment.AlignCenter)
        self.__caption: QLabel = self._make_caption()
        self.__release: QLabel = widget(QLabel, self._TILE_RELEASE_HANDLE)
        self.__release.setAlignment(_Alignment.AlignHCenter | _Alignment.AlignTop)

        layout: QVBoxLayout = box_layout(QVBoxLayout, self.__poster, self.__caption, self.__release,
                                         margins = square_margins(0), spacing = 5)
        self.setLayout(layout)

    def set_card(self, movie: Movie, image: QImage) -> None:
        """
        Displays a movie. Must be called on the GUI thread.

        The QImage is converted to a QPixmap here, since QPixmap is not thread-safe.
        It is scaled once to the poster size, so only the small result is kept.

        :param movie: Movie to display
        :param image: Full-size poster
        """
        self.__movie = movie
        self.__image = image
        self.__title = movie.title
        self.__caption.setText(movie.title)
        self.__caption.setToolTip(movie.title)
        if self.__size is not None:  # attempt to fix caption/poster dimensions
            self._update_poster_pixmap(self.__size.height(), self.__size.width())
            self._sync_caption_elision(self.__size.width())
        else: self.__poster.setPixmap(QPixmap.fromImage(image))
        year: int = datetime.strptime(movie.release_date, "%Y-%m-%d").year
        self.__release.setText(str(year))
        self.setCursor(Qt.CursorShape.PointingHandCursor)  # indicate frame is clickable

    def clear(self) -> None:
        """
        Erases the current move from the tile
        """
        self.__movie = None
        self.__image = None
        self.__title = ""
        self.__poster.clear()
        self.__caption.clear()
        self.__release.clear()
        self.__caption.setToolTip("")
        self.unsetCursor()  # indicate the frame is no-longer clickable

    @property
    def has_card(self) -> bool:
        """
        :return: True if the tile is currently displaying a movie
        """
        return self.__movie is not None

    def resizeEvent(self, event: QResizeEvent) -> None:  # fix image scaling to automatically fit bounds
        size: QSize = event.size()
        if not self.__size is None:
            w, h = size.width(), size.height()
            if w >= self.__size.width() and h >= self.__size.height():
                self.__size = size  # try to figure out how the grid typically sizes its children
        else: self.__size = size
        self._update_poster_pixmap(self.__size.height(), self.__size.width())
        self._sync_caption_elision(self.__size.width())
        super().resizeEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if (event.button() == Qt.MouseButton.LeftButton
                and self.isEnabled() and self.__movie is not None
                and self._clicked_content(event.position().toPoint())):
            self.clicked.emit(self.__movie)
        super().mouseReleaseEvent(event)

    def _update_poster_pixmap(self, max_height: int, max_width: Optional[int] = None) -> None:  # scale images
        if self.__image is None or self.__image.isNull() or max_height <= 0: return
        # On modern monitors, 1 image pixel might be displayed by many physical pixels
        # Thus, when rescaling, we need to first scale the image by the monitor's dpr.
        dpr: float = self.devicePixelRatioF()
        target_h: int = max(1, round(max_height * dpr))
        target_w: int = max(1, round(target_h * (2 / 3)))
        if max_width is not None:
            if max_width <= 0: return  # invalid image size
            max_w_px: int = max(1, round(max_width * dpr))
            target_w = min(target_w, max_w_px)  # constrain by max width
        scaled: QImage = self.__image.scaled(target_w, target_h,
                                             Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
        pixmap: QPixmap = QPixmap.fromImage(scaled)
        pixmap.setDevicePixelRatio(dpr)  # inform Qt that the image was scaled by dpr
        self.__poster.setPixmap(pixmap)

    def _clicked_content(self, position: QPoint) -> bool:  # check user actually clicked on an element
        for element in (self.__poster, self.__caption, self.__release):
            if element.geometry().contains(position):
                return True
        return False

    def _sync_caption_elision(self, target_width: int) -> None:  # ensure title text cannot escape its bounding box
        elided: str = self.__caption.fontMetrics().elidedText(self.__title,
            Qt.TextElideMode.ElideRight, max(0, target_width))
        if elided != self.__caption.text():
            self.__caption.setText(elided)

    @classmethod
    def _make_caption(cls) -> QLabel:
        label: QLabel = widget(QLabel, cls._TILE_CAPTION_HANDLE)
        label.setAlignment(_Alignment.AlignHCenter | _Alignment.AlignTop)
        label.setWordWrap(False)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        return label
