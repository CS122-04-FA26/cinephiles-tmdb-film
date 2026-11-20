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
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from cinephiles_tmdb_film.ui.frames.banner import Banner
from cinephiles_tmdb_film.utils.constants import Project, WINDOW_WIDTH, WINDOW_HEIGHT
from cinephiles_tmdb_film.ui.ui_helpers import make_widget, make_box_layout, make_fixed_spacer, make_stretch_spacer
from cinephiles_tmdb_film.feed.thread import FeedWorker


class MainWindow(QWidget):
    _FRAME_WINDOW_HANDLE: str = "Window"

    def __init__(self, worker: FeedWorker, parent: Optional[QWidget] = None) -> None:
        """
        :param worker: Feed worker instance, to be called on another thread
        """
        super().__init__(parent)
        self._init_window()
        self.__worker: FeedWorker = worker
        self.__shut_down: bool = False

        self.__banner: Banner = Banner()

        root: QFrame = make_widget(QFrame, self._FRAME_WINDOW_HANDLE, self)
        root.setStyleSheet("""
            QFrame#Window {
                background-color: white;
                border-radius: 15px;
            }
        """)  # remove this when we add QSS (qt stylesheets)

        root_layout: QVBoxLayout = make_box_layout(QVBoxLayout, self.__banner,
                                                   spacing = 10, margins = (12, 12, 12, 12))
        root.setLayout(root_layout)

        body: QHBoxLayout = QHBoxLayout()
        body.setSpacing(10)
        root_layout.addLayout(body, 1)

        outer: QVBoxLayout = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(root)

        self._connect_signals()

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

    def _connect_signals(self) -> None:
        # Banner buttons
        self.__banner.minimize_requested.connect(self.showMinimized)
        self.__banner.close_requested.connect(self.close)

    @Slot(object)
    def _on_favorites_changed(self, favorites: Sequence[object]) -> None:
        self.__banner.set_picked_count(len(favorites))

    @Slot(str)
    def _on_error(self, message: str) -> None: print(message)  # back-end suffered an error

    def closeEvent(self, event: QCloseEvent) -> None:  # override
        if not self.__shut_down:  # avoid calling shutdown multiple times
            self.__shut_down = True
            self.hide()  # the worker may take a moment to finish its current step
            self.__worker.shutdown()
        super().closeEvent(event)
