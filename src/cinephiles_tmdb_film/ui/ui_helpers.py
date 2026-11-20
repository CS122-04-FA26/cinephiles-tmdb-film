"""
Project: cinephiles-tmdb-film
File: ui_helpers.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-20
"""

from typing import TypeVar

from PySide6.QtWidgets import QBoxLayout, QSpacerItem, QWidget, QSizePolicy

_BoxLayout = TypeVar("_BoxLayout", bound = QBoxLayout)
_Widget = TypeVar("_Widget", bound = QWidget)

SizePolicy: type[QSizePolicy.Policy] = QSizePolicy.Policy

def make_widget(widget_type: type[_Widget], handle: str, *args, **kwargs) -> _Widget:
    """
    :param widget_type: Widget object to be constructed
    :param handle: Handle name for QSS element selectors
    :param args: Parameter arguments for the constructor
    :param kwargs: Keyword arguments for the constructor
    :return: Constructed widget instance
    """
    widget: _Widget = widget_type(*args, **kwargs)
    widget.setObjectName(handle)  # shorthand to set object names
    return widget

def make_box_layout(layout_type: type[_BoxLayout], *items: QWidget | QSpacerItem,
                    spacing: int = 0, margins: tuple[int, int, int, int] = (0, 0, 0, 0)) -> _BoxLayout:
    """
    :param layout_type: Layout type to be constructed
    :param items: Vararg items to be inserted into the layout, in order
    :param spacing: (Optional) Internal spacing of the items, or 0
    :param margins: (Optional) External spacing of the layout, or 0's
    :return: Box layout instance
    """
    layout: _BoxLayout = layout_type()
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    for item in items:
        if isinstance(item, QWidget):
            layout.addWidget(item)
        else: layout.addItem(item)
    return layout

def make_stretch_spacer(width: int = 0, height: int = 0,
                        horizontal: SizePolicy = SizePolicy.Expanding,
                        vertical: SizePolicy = SizePolicy.Minimum) -> QSpacerItem:
    """
    :param width: (Optional) Normal width of the spacer, or 0
    :param height: (Optional) Normal height of the spacer, or 0
    :param horizontal: Horizontal sizing policy of the spacer, or expanding (stretch)
    :param vertical: Vertical sizing policy of the spacer, or minimum
    :return: Spacer item instance
    """
    return QSpacerItem(width, height, horizontal, vertical)

def make_fixed_spacer(width: int = 0, height: int = 0,
                      horizontal: SizePolicy = SizePolicy.Fixed,
                      vertical: SizePolicy = SizePolicy.Minimum) -> QSpacerItem:
    """
    :param width: (Optional) Normal width of the spacer, or 0
    :param height: (Optional) Normal height of the spacer, or 0
    :param horizontal: Horizontal sizing policy of the spacer, or fixed
    :param vertical: Vertical sizing policy of the spacer, or minimum
    :return: Spacer item instance
    """
    return QSpacerItem(width, height, horizontal, vertical)
