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
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton

from cinephiles_tmdb_film.utils.constants import Project, STAGE_MARGINS
from cinephiles_tmdb_film.ui.ui_helpers import *


class BannerFrame(QFrame):
    HEIGHT: Final[int] = 62

    minimize_requested: SignalInstance = Signal()
    close_requested: SignalInstance = Signal()
    favorites_requested: SignalInstance = Signal()

    # Handles make styling elements significantly easier, similar to ID selectors in HTML
    _BANNER_HANDLE: str = "Banner"
    _BANNER_TITLE_HANDLE: str = "Banner-Title"
    _BANNER_COUNT_HANDLE: str = "Banner-Count"
    _BANNER_MINIMIZE_HANDLE: str = "Banner-Minimize"
    _BANNER_CLOSE_HANDLE: str = "Banner-Close"

    _BANNER_COUNT_FMT: str = "Favorite Films Selected: {count}"

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        """
        :param parent: (Optional) Parent owner of the frame
        """
        super().__init__(parent)
        self.setObjectName(self._BANNER_HANDLE)
        self.setFixedHeight(self.HEIGHT)

        self.__title: QLabel = self._make_label(self._BANNER_TITLE_HANDLE, Project.NAME)
        self.__count: _ClickableLabel = widget(_ClickableLabel, self._BANNER_COUNT_HANDLE)
        self.__count.clicked.connect(self.favorites_requested)  # alert main window user wants favorites

        # Main window is removing default OS buttons, so we must re-make them
        self.__minimize: QPushButton = self._make_control(
            self._BANNER_MINIMIZE_HANDLE, "━", self.minimize_requested)
        self.__close: QPushButton = self._make_control(
            self._BANNER_CLOSE_HANDLE, "✖", self.close_requested)
        self.set_picked_count(0)

        layout: QLayout = box_layout(QHBoxLayout, fixed_spacer(8), self.__title,
                                     stretch_spacer(), self.__count, fixed_spacer(16),
                                     self.__minimize, self.__close, spacing = 16,
                                     margins = uniform_margins(16, STAGE_MARGINS))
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
        label: QLabel = widget(QLabel, handle, text)
        # This stops the labels themselves from preventing the frame from being dragged
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        return label

    @staticmethod
    def _make_control(handle: str, symbol: str, signal: SignalInstance) -> QPushButton:
        button: QPushButton = widget(QPushButton, handle, symbol)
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


class _ClickableLabel(QLabel):
    clicked: SignalInstance = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setCursor(Qt.CursorShape.PointingHandCursor)  # indicate label is clickable

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()  # consume event so that does not get dragged
        else: super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if (event.button() == Qt.MouseButton.LeftButton
                and self.rect().contains(event.position().toPoint())):
            self.clicked.emit()  # press only fires events if mouse release is over the label
        super().mouseReleaseEvent(event)
