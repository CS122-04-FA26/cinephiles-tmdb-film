"""
Project: cinephiles-tmdb-film
File: film_select.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-20
"""

from typing import Optional, Sequence
from math import ceil, sqrt

from PySide6.QtCore import Qt, Signal, Slot, SignalInstance
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QPushButton, QVBoxLayout

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.utils.constants import MOVIE_BATCH_SIZE
from cinephiles_tmdb_film.ui.ui_helpers import *
from cinephiles_tmdb_film.ui.frames.film_tile import MovieTile

_Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag


class FilmSelectFrame(QFrame):
    movie_picked: SignalInstance = Signal(object)
    batch_requested: SignalInstance = Signal()
    movie_hovered = Signal(object, object)
    hover_ended = Signal()

    _SELECT_FRAME_HANDLE: str = "Select"
    _SELECT_TITLE_HANDLE: str = "Select-Title"
    _SELECT_SKIP_HANDLE: str = "Select-Skip"

    _LABEL_TITLE_TEXT: str = "Film Select"
    _CONTROL_SKIP_TEXT: str = f"Skip / Load {MOVIE_BATCH_SIZE} New Films"

    # Create number of columns / rows of film cards that maintain the ratio
    _COLUMNS_TO_ROWS_RATIO: int = 2  # 2 columns per 1 rows
    _COLUMNS: int = ceil(sqrt(_COLUMNS_TO_ROWS_RATIO * MOVIE_BATCH_SIZE))
    _ROWS: int = ceil(MOVIE_BATCH_SIZE / _COLUMNS)

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        """
        :param parent: (Optional) Parent owner of the frame
        """
        super().__init__(parent)
        self.setObjectName(self._SELECT_FRAME_HANDLE)
        self.__locked: bool = False  # fail-safe check to determine if controls can respond to actions

        header: QLabel = widget(QLabel, self._SELECT_TITLE_HANDLE, self._LABEL_TITLE_TEXT)
        self.__grid: QGridLayout = self._make_grid()
        self._initialize_cards()

        self.__skip_button: QPushButton = self._make_skip_button()
        self.__skip_button.clicked.connect(self._on_skip_clicked)

        layout: QVBoxLayout = box_layout(QVBoxLayout, header, self.__grid, self.__skip_button,
                                         spacing = 12, margins = (20, 16, 20 ,20))
        layout.setStretch(1, 1)  # gives the grid stretching priority over everything else
        self.setLayout(layout)
        self.lock()  # cold start-up, first batch is not ready yet, so leave locked

    @property
    def locked(self) -> bool:
        """
        :return: True if the controls of the panel are disabled
        """
        return self.__locked

    def lock(self) -> None:
        """
        Disables the controls of the panel, preventing future selections
        """
        if self.__locked: return
        self.__locked = True
        self._mutate_lock(True)  # enable the lock

    @Slot(object)
    def show_batch(self, cards: Sequence[MovieCard]) -> None:
        """
        Sets a new batch of films into the panel, unlocking all frames

        :param cards: Movie cards to be slotted into the select frame
        """
        for tile, (movie, image) in zip(self.__tiles, cards):
            tile.set_card(movie, image)
        self._mutate_lock(False)  # disable the lock
        self.__locked = False

    @Slot(int)
    def _on_tile_clicked(self, movie: Movie) -> None:  # favorite chosen & user wants new set of movies
        if self.__locked: return
        self.lock()
        self.movie_picked.emit(movie)  # inform backend that statistics must be updated
        for tile in self.__tiles: tile.clear()  # prevent stale images
        self.batch_requested.emit()

    @Slot()
    def _on_skip_clicked(self) -> None:  # user wants a new set of movies
        if self.__locked: return
        self.lock()
        self.batch_requested.emit()

    def _initialize_cards(self) -> None:
        self.__tiles: list[MovieTile] = list()
        for i in range(MOVIE_BATCH_SIZE):
            tile: MovieTile = MovieTile()
            # Tile event connections
            tile.clicked.connect(self._on_tile_clicked)
            tile.hovered.connect(self.movie_hovered)
            tile.hover_ended.connect(self.hover_ended)
            self.__tiles.append(tile)
            self.__grid.addWidget(tile, i // self._COLUMNS, i % self._COLUMNS)
        # Spread out rows & columns evenly
        for column in range(self._COLUMNS):
            self.__grid.setColumnStretch(column, 1)
        for row in range(self._ROWS):
            self.__grid.setRowStretch(row, 1)

    def _mutate_lock(self, state: bool) -> None:  # True: lock, False: unlock
        if self.__locked == state: return  # should never occur
        enabled: bool = not state
        self.__skip_button.setEnabled(enabled)
        for tile in self.__tiles:
            tile.setEnabled(enabled)

    @classmethod
    def _make_skip_button(cls) -> QPushButton:
        skip_button: QPushButton = widget(QPushButton, cls._SELECT_SKIP_HANDLE, cls._CONTROL_SKIP_TEXT)
        skip_button.setFixedHeight(40)
        skip_button.setCursor(Qt.CursorShape.PointingHandCursor)
        return skip_button

    @classmethod
    def _make_grid(cls) -> QGridLayout:
        grid: QGridLayout = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(16)
        # If we have an un-even movie count, we want the movies to start from top left
        grid.setAlignment(_Alignment.AlignLeft | _Alignment.AlignTop)
        return grid
