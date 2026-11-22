"""
Project: cinephiles-tmdb-film
File: poster.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-22
"""

from typing import Optional

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QImage, QResizeEvent, QPixmap
from PySide6.QtWidgets import QLabel

from cinephiles_tmdb_film.ui.ui_helpers import *


class PosterLabel(QLabel):  # labels are used for images as well
    def __init__(self) -> None:
        super().__init__()
        self.__image: Optional[QImage] = None

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(SizePolicy.Ignored, SizePolicy.Ignored)  # pixmap must not set the size
        self.setMinimumSize(1, 1)  # don't let width/height go to 0

    def set_image(self, image: Optional[QImage]) -> None:
        """
        :param image: Image to-be displayed, or blank if None
        """
        self.__image = image
        self._rescale()

    @property
    def image(self) -> Optional[QImage]:
        """
        :return: Image in which the poster is displaying, if any
        """
        return self.__image

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._rescale()

    def _rescale(self) -> None:
        if self.__image is None or self.__image.isNull() or self.width() <= 0 or self.height() <= 0:
            self.clear(); return
        # On modern monitors, 1 image pixel might be displayed by many physical pixels
        # Thus, when rescaling, we need to first scale the image by the monitor's dpr.
        dpr: float = self.devicePixelRatioF()
        target: QSize = QSize(round(self.width() * dpr), round(self.height() * dpr))
        pixmap: QPixmap = QPixmap.fromImage(self.__image.scaled(
            target, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        pixmap.setDevicePixelRatio(dpr)  # inform Qt that the image was scaled by dpr
        self.setPixmap(pixmap)
