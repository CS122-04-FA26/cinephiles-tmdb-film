"""
Project: cinephiles-tmdb-film
File: taste_profile.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-23
"""

from typing import Optional, Sequence

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from cinephiles_tmdb_film.ui.ui_helpers import *

_Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag


class TasteProfilePanel(QFrame):
    _PROFILE_HEADER_TEXT: str = "Your Taste Profile"
    _PROFILE_EMPTY_TEXT: str = "Select your favorite films to start building your taste profile."

    _PROFILE_FRAME_HANDLE: str = "TasteProfile"
    _PROFILE_HEADER_HANDLE: str = "TasteProfile-Header"
    _PROFILE_EMPTY_HANDLE: str = "TasteProfile-Empty"
    _ROW_FRAME_HANDLE: str = "Taste-Profile-Row"
    _ROW_TITLE_HANDLE: str = "TasteProfile-Row-Title"
    _ROW_ENTRY_HANDLE: str = "TasteProfile-Row-Entry"

    def __init__(self, parent: Optional[QFrame] = None) -> None:
        super().__init__(parent)
        self.setObjectName(self._PROFILE_FRAME_HANDLE)

        header: QLabel = self._make_label(self._PROFILE_HEADER_HANDLE, text = self._PROFILE_HEADER_TEXT)
        self.__rows: QVBoxLayout = box_layout(QVBoxLayout, spacing = 10)  # rows are cleared on favorites-changed
        layout: QVBoxLayout = box_layout(QVBoxLayout, header, self.__rows,
                                         stretch_spacer(vertical = SizePolicy.Expanding),  # keep rows bunched at top
                                         spacing = 14, margins = square_margins(16))
        self.setLayout(layout)
        self._insert_empty_message()

    @Slot(object)
    def set_statistics(self, statistics: Sequence[object]) -> None:
        """
        Sets statistics (Stat Title, Stat Message) into the taste profile

        This should also be called through a connection after the program loads

        :param statistics: Statistics to be set into the taste profile frame
        """
        self._clear_rows()
        for title, message in statistics:
            self.__rows.addWidget(self._make_row(title, message))

    def _insert_empty_message(self) -> None:  # puts the empty message into the profile frame
        empty: QLabel = self._make_label(self._PROFILE_EMPTY_HANDLE, text = self._PROFILE_EMPTY_TEXT)
        self.__rows.addItem(stretch_spacer(height = 100))
        self.__rows.addWidget(empty)

    def _clear_rows(self) -> None:  # eject all widgets from the row layout
        while (item := self.__rows.takeAt(0)) is not None:  # pop at index 0 is O(1) in Qt
            lbl: Optional[QLabel] = item.widget()  # documentation says this can be None
            if lbl is not None:
                lbl.setParent(None)
                lbl.deleteLater()  # schedule it for deletion, sits in memory otherwise

    @staticmethod
    def _make_label(handle: str, h_align: _Alignment = _Alignment.AlignHCenter, text: str = str()):
        label: QLabel = widget(QLabel, handle)
        label.setAlignment(h_align)
        label.setWordWrap(True)
        label.setText(text)
        return label

    @classmethod
    def _make_row(cls, title: str, message: str) -> QFrame:
        row: QFrame = widget(QFrame, cls._ROW_FRAME_HANDLE)
        header: QLabel = cls._make_label(cls._ROW_TITLE_HANDLE, text = title.strip())
        msg: QLabel = cls._make_label(cls._ROW_ENTRY_HANDLE, _Alignment.AlignLeft, message)
        msg.setSizePolicy(SizePolicy.Expanding, SizePolicy.Preferred)  # msg takes up the whole width
        layout: QVBoxLayout = box_layout(QVBoxLayout, header, msg, spacing = 6, margins = square_margins(0))
        row.setLayout(layout)
        return row
