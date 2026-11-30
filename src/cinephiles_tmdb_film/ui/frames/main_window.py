"""
Project: cinephiles-tmdb-film
File: main_window.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from __future__ import annotations

from typing import Optional, Sequence

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout

from cinephiles_tmdb_film.ui.frames.banner import BannerFrame
from cinephiles_tmdb_film.ui.frames.favorites_dialog import FavoritesDialog
from cinephiles_tmdb_film.ui.frames.film_select import FilmSelectFrame
from cinephiles_tmdb_film.ui.frames.spotlight import SpotlightPanel
from cinephiles_tmdb_film.ui.frames.taste_profile import TasteProfilePanel
from cinephiles_tmdb_film.utils.constants import Project, WINDOW_WIDTH, WINDOW_HEIGHT, STAGE_MARGINS
from cinephiles_tmdb_film.feed.thread import FeedWorker
from cinephiles_tmdb_film.ui.ui_helpers import *


class MainWindow(QWidget):
    _FRAME_WINDOW_HANDLE: str = "Window"
    _FRAME_WING_WIDTH: int = 300

    def __init__(self, worker: FeedWorker, parent: Optional[QWidget] = None) -> None:
        """
        :param worker: Feed worker instance, to be called on another thread
        """
        super().__init__(parent)
        self.__worker: FeedWorker = worker
        self.__shut_down: bool = False

        self._init_window()
        self.__banner: BannerFrame = BannerFrame()
        self.__spotlight: SpotlightPanel = self._make_spotlight()
        self.__select: FilmSelectFrame = FilmSelectFrame()
        self.__taste_profile: TasteProfilePanel = self._make_taste_profile()
        self.__body: QHBoxLayout = self._build_layout()
        self.__favorites: tuple[Movie, ...] = tuple()  # needed for signals
        self._connect_signals()

    def _build_layout(self) -> QHBoxLayout:  # body consists of the primary elements of the GUI
        body: QHBoxLayout = box_layout(QHBoxLayout,
                                       self.__spotlight, self.__select, self.__taste_profile,
                                       spacing = 10, margins = (STAGE_MARGINS, 0, STAGE_MARGINS, STAGE_MARGINS))
        self.__root: QFrame = widget(QFrame, self._FRAME_WINDOW_HANDLE, self)
        root_layout: QVBoxLayout = box_layout(QVBoxLayout, self.__banner, body, spacing = 10)
        root_layout.setStretchFactor(body, 1)  # ensures body gets extra space while banner does not
        self.__root.setLayout(root_layout)
        outer: QVBoxLayout = box_layout(QVBoxLayout, self.__root, margins = square_margins(0))
        self.setLayout(outer)
        return body

    def _init_window(self) -> None:
        self.setWindowTitle(Project.NAME)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowMinimizeButtonHint
                            | Qt.WindowType.FramelessWindowHint)  # remove window dressing / controls
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)  # only way to make rounded corners visible
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)

    def start(self) -> None:
        """
        Informs the worker thread that it can begin its event loop

        This method should be called after show().
        Shortly afterward, elements of the GUI will begin to unlock as the pool fills.
        """
        self.__worker.launch()
        self.__worker.request_batch.emit()  # the worker remembers it until its feed is ready

    def closeEvent(self, event: QCloseEvent) -> None:  # override
        if not self.__shut_down:  # avoid calling shutdown multiple times
            self.__shut_down = True
            self.hide()  # the worker may take a moment to finish its current step
            self.__worker.shutdown()
        super().closeEvent(event)

    def _connect_signals(self) -> None:
        # Banner -> MainWindow, window controls & modal
        self.__banner.minimize_requested.connect(self.showMinimized)
        self.__banner.close_requested.connect(self.close)
        self.__banner.favorites_requested.connect(self._on_favorites_requested)
        # Worker -> Banner, display favorite count
        self.__worker.favorites_changed.connect(self._on_favorites_changed)
        # Worker -> MainWindow, error printing
        self.__worker.error.connect(self._on_error)
        # Worker -> FilmSelect, assorted films ready to display
        self.__worker.batch_ready.connect(self.__select.show_batch)
        # FilmSelect -> Worker, movie selected & new film batch needed
        self.__select.movie_picked.connect(self.__worker.toggle_favorite)
        self.__select.batch_requested.connect(self.__worker.request_batch)
        # FilmSelect -> Spotlight
        self.__select.movie_hovered.connect(self.__spotlight.target)
        self.__select.hover_ended.connect(self.__spotlight.clear)
        # Worker -> Taste Profile, updating statistics
        self.__worker.statistics_changed.connect(self.__taste_profile.set_statistics)

    @Slot(object)
    def _on_favorites_changed(self, favorites: Sequence[object]) -> None:
        self.__favorites = tuple(favorites)  # save favorites for later requests
        self.__banner.set_picked_count(len(self.__favorites))

    @Slot()
    def _on_favorites_requested(self) -> None:
        if not self.__favorites: return  # no favorites to display
        dialog: FavoritesDialog = FavoritesDialog(self.__favorites, self)
        dialog.movie_toggled.connect(self.__worker.toggle_favorite)
        dialog.exec()
        dialog.deleteLater()  # garbage recycle the frame manually

    @Slot(str)
    def _on_error(self, message: str) -> None: print(message)  # back-end suffered an error

    @classmethod
    def _make_taste_profile(cls) -> TasteProfilePanel:
        taste_profile: TasteProfilePanel = TasteProfilePanel()
        taste_profile.setFixedWidth(cls._FRAME_WING_WIDTH)
        return taste_profile

    @classmethod
    def _make_spotlight(cls) -> SpotlightPanel:
        spotlight: SpotlightPanel = SpotlightPanel()
        spotlight.setFixedWidth(cls._FRAME_WING_WIDTH)
        return spotlight
