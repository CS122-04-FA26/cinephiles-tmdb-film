"""
Project: cinephiles-tmdb-film
File: favorites_dialog.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-29
"""

from math import floor
from typing import Iterable

from PySide6.QtCore import Signal, SignalInstance, Slot, QEvent
from PySide6.QtGui import QShowEvent
from PySide6.QtWidgets import QDialog, QLabel, QListWidget, QListWidgetItem, QVBoxLayout

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.utils.util import datestr_to_year
from cinephiles_tmdb_film.utils.util import percentage
from cinephiles_tmdb_film.ui.ui_helpers import *


class FavoritesDialog(QDialog):
    movie_toggled: SignalInstance = Signal(object)

    _FAVORITES_FRAME_HANDLE: str = "Favorites"
    _FAVORITES_TITLE_HANDLE: str = "Favorites-Title"
    _FAVORITES_HINT_HANDLE: str = "Favorites-Hint"
    _FAVORITES_LIST_HANDLE: str = "Favorites-List"

    _TITLE_TEXT: str = "Your Favorite Films"
    _HINT_TEXT: str = "Double-click a film to remove it from your favorites"

    _WINDOW_WIDTH_SCALAR: float = percentage(50)
    _WINDOW_HEIGHT_SCALAR: float = percentage(75)

    def __init__(self, favorites: Iterable[Movie], parent: QWidget) -> None:
        """
        :param favorites: Film favorites to be displayed
        :param parent: Owner of the modal window, required
        """
        super().__init__(parent, Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self._init_dialog(parent)

        title: QLabel = widget(QLabel, self._FAVORITES_TITLE_HANDLE,
                               self._TITLE_TEXT, align = Alignment.AlignHCenter)
        hint: QLabel = widget(QLabel, self._FAVORITES_HINT_HANDLE,
                              self._HINT_TEXT,align = Alignment.AlignHCenter)

        self.__list: QListWidget = self._make_widget_list()
        self._populate(favorites)

        layout: QVBoxLayout = box_layout(QVBoxLayout, title, hint, self.__list)
        layout.setStretchFactor(self.__list, 1)  # the list takes all spare height
        self.setLayout(layout)

    def showEvent(self, event: QShowEvent) -> None:  # override
        super().showEvent(event)
        owner: QWidget = self.parentWidget().window()
        # Since we've removed the decoration of the modal window, we need
        # to make sure the modal appears in the ce nter of the main window.
        self.move(owner.frameGeometry().center() - self.rect().center())

    def changeEvent(self, event: QEvent) -> None:  # override
        if event.type() == QEvent.Type.ActivationChange and not self.isActiveWindow():  # did we lose focus?
            self.close()
            self.deleteLater()  # garbage collect
        else: super().changeEvent(event)

    @Slot(QListWidgetItem)
    def _on_item_double_clicked(self, item: QListWidgetItem) -> None:
        movie: Movie = item.data(Qt.ItemDataRole.UserRole)
        self.__list.takeItem(self.__list.row(item))  # eject move from the list so it can't be clicked again
        self.movie_toggled.emit(movie)

    def _populate(self, favorites: Iterable[Movie]) -> None:
        # Keep order consistent so that the modal shows movies where the user expects
        for movie in sorted(favorites, key = lambda m: m.title.casefold()):  # casefold is more ideal lower()
            item: QListWidgetItem = QListWidgetItem(self._format_entry(movie))
            item.setData(Qt.ItemDataRole.UserRole, movie)  # each individual item needs to remember its movie instance
            item.setTextAlignment(Alignment.AlignCenter)
            self.__list.addItem(item)

    def _make_widget_list(self) -> QListWidget:
        widgets: QListWidget = widget(QListWidget, self._FAVORITES_LIST_HANDLE)
        widgets.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)  # remove horizontal scrolling
        widgets.itemDoubleClicked.connect(self._on_item_double_clicked)
        return widgets

    @staticmethod
    def _format_entry(movie: Movie) -> str:  # at this point, this should probably be a method in the movie class
        year: int = datestr_to_year(movie.release_date)
        return f"{movie.title} ({year})" if year else movie.title

    def _init_dialog(self, parent: QWidget) -> None:
        self.setObjectName(self._FAVORITES_FRAME_HANDLE)
        self.setFixedWidth(floor(self._WINDOW_WIDTH_SCALAR * parent.width()))
        self.setFixedHeight(floor(self._WINDOW_HEIGHT_SCALAR * parent.height()))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)  # allow for transparency of frame below
