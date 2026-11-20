"""
Project: cinephiles-tmdb-film
File: banner.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-20
"""

from typing import Optional, Final

from PySide6.QtCore import Qt, Signal, Slot, SignalInstance
from PySide6.QtGui import QMouseEvent, QWindow
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QLayout

from cinephiles_tmdb_film.utils.constants import Project
from cinephiles_tmdb_film.ui.ui_helpers import make_stretch_spacer, make_fixed_spacer, make_box_layout, make_widget


class Banner(QFrame):
    HEIGHT: Final[int] = 52

    minimize_requested: SignalInstance = Signal()
    close_requested: SignalInstance = Signal()

    # Handles make styling elements significantly easier, similar to ID selectors in HTML
    _BANNER_HANDLE: str = "Banner"
    _BANNER_TITLE_HANDLE: str = "Banner-Title"
    _BANNER_COUNT_HANDLE: str = "Banner-Count"
    _CONTROL_MINIMIZE_HANDLE: str = "Control-Minimize"
    _CONTROL_CLOSE_HANDLE: str = "Control-Close"

    _BANNER_COUNT_FMT: str = "Favorite Films Selected: {count}"

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        """
        :param title: Project name shown on the left
        """
        super().__init__(parent)
        self.setObjectName(self._BANNER_HANDLE)
        self.setFixedHeight(self.HEIGHT)

        self.__title: QLabel = self._make_label(self._BANNER_TITLE_HANDLE, Project.NAME)
        self.__count: QLabel = self._make_label(self._BANNER_COUNT_HANDLE)

        # Main window is removing default OS buttons, so we must re-make them
        self.__minimize: QPushButton = self._make_control(
            self._CONTROL_MINIMIZE_HANDLE, "━", self.minimize_requested)
        self.__close: QPushButton = self._make_control(
            self._CONTROL_CLOSE_HANDLE, "✖", self.close_requested)
        self.set_picked_count(0)

        layout: QLayout = make_box_layout(QHBoxLayout, make_fixed_spacer(8), self.__title,
                                          make_stretch_spacer(), self.__count, make_fixed_spacer(16),
                                          self.__minimize, self.__close, spacing = 16, margins = (24, 0, 16, 0))
        self.setLayout(layout)

    @Slot(int)
    def set_picked_count(self, count: int) -> None:
        """
        Listener to be called when the user's favorite movies change

        :param count: Number of movies currently in the user's favorites
        """
        self.__count.setText(self._BANNER_COUNT_FMT.format(count = count))

    @staticmethod
    def _make_label(handle: str, text: Optional[str] = None) -> QLabel:
        label: QLabel = make_widget(QLabel, handle, text)
        # This stops the labels themselves from preventing the frame from being dragged
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        return label

    @staticmethod
    def _make_control(handle: str, symbol: str, signal: SignalInstance) -> QPushButton:
        button: QPushButton = make_widget(QPushButton, handle, symbol)
        button.setFlat(True)  # makes buttons easier to style
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # no 'focus' outline etc
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(signal)  # callback action
        return button

    def mousePressEvent(self, event: QMouseEvent) -> None:  # allow banner to response to click events
        if event.button() == Qt.MouseButton.LeftButton:
            handle: QWindow = self.window().windowHandle()
            if handle is not None:
                handle.startSystemMove()  # tell operating system we want the window dragged
                event.accept(); return  # consume the event
        super().mousePressEvent(event)  # event pass-through
