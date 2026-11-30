"""
Project: cinephiles-tmdb-film
File: ui_helpers.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-20
"""

from typing import TypeVar, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QBoxLayout, QSpacerItem, QWidget, QSizePolicy, QLayout

_BoxLayout = TypeVar("_BoxLayout", bound = QBoxLayout)
_Widget = TypeVar("_Widget", bound = QWidget)

SizePolicy: type[QSizePolicy.Policy] = QSizePolicy.Policy
Alignment: type[Qt.AlignmentFlag] = Qt.AlignmentFlag
Window: type[Qt.WindowType] = Qt.WindowType

def square_margins(width: int) -> tuple[int, int, int, int]:
    """
    :param width: Width of the margins, on all sides
    :return: Uniformly distributed margins of specified width
    """
    return width, width, width, width

def uniform_margins(width: int, height: int) -> tuple[int, int, int, int]:
    """
    :param width: Width of the margins, on both sides
    :param height: Height of the margins, on both top & bottom
    :return: Uniformly distributed margins of specified dimensions
    """
    return width, height, width, height

def tall_margins(width: int) -> tuple[int, int, int, int]:
    """
    :param width: Width of the margins, on both sides
    :return: Margins with width applied only to the sides
    """
    return width, 0, width, 0

def wide_margins(height: int) -> tuple[int, int, int, int]:
    """
    :param height: Height of the margins, on both top & bottom
    :return: Margins with height applied only to the top & bottom
    """
    return 0, height, 0, height

def widget(widget_type: type[_Widget], handle: str, *args, align: Optional[Alignment] = None, **kwargs) -> _Widget:
    """
    :param widget_type: Widget object to be constructed
    :param handle: Handle name for QSS element selectors
    :param args: (Optional) Parameter arguments for the constructor
    :param align: (Optional) Optional alignment of the widget
    :param kwargs: (Optional) Keyword arguments for the constructor
    :return: Constructed widget instance
    """
    wgt: _Widget = widget_type(*args, **kwargs)
    wgt.setObjectName(handle)  # shorthand to set object names
    if align is not None and hasattr(wgt, "setAlignment"):
        wgt.setAlignment(align)  # some widgets support this function
    return wgt

def box_layout(layout_type: type[_BoxLayout], *items: QWidget | QLayout | QSpacerItem,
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
        elif isinstance(item, QLayout):
            layout.addLayout(item)
        else: layout.addItem(item)
    return layout

def stretch_spacer(width: int = 0, height: int = 0,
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

def fixed_spacer(width: int = 0, height: int = 0,
                 horizontal: SizePolicy = SizePolicy.Fixed, vertical: SizePolicy = SizePolicy.Minimum) -> QSpacerItem:
    """
    :param width: (Optional) Normal width of the spacer, or 0
    :param height: (Optional) Normal height of the spacer, or 0
    :param horizontal: Horizontal sizing policy of the spacer, or fixed
    :param vertical: Vertical sizing policy of the spacer, or minimum
    :return: Spacer item instance
    """
    return QSpacerItem(width, height, horizontal, vertical)
