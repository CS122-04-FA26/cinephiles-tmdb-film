"""
Project: cinephiles-tmdb-film
File: cinephiles_app.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from importlib.resources import files
from importlib.resources.abc import Traversable

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.ui.frames.main_window import MainWindow
from cinephiles_tmdb_film.feed.thread import FeedWorker
from cinephiles_tmdb_film.ui.resources.styles.style_loader import StyleLoader


class CinephilesApp:
    _STYLESHEETS_RESOURCE: str = "cinephiles_tmdb_film.ui.resources.styles"  # importlib path
    _IMAGES_RESOURCE: str = "cinephiles_tmdb_film.ui.resources.images"  # importlib path
    _ICON_FILENAME: str = "icon-512.png"

    _DEBUG_STYLING: bool = False  # shows borders on every element

    @classmethod
    def run(cls, api: TMDBClient, *args) -> int:
        """
        Runs & displays the GUI window, holding the thread until closed

        :param api: TMDB API client instance
        :param args: Command line arguments
        :return: GUI exit status code
        """
        app: QApplication = QApplication(list(args))
        cls.apply_icon(app)
        if cls._DEBUG_STYLING:
            cls.apply_debug_stylesheet(app)
        else: cls.apply_stylesheets(app)

        worker: FeedWorker = FeedWorker(api)
        window: MainWindow = MainWindow(worker)
        window.show()
        window.start()  # begins the worker thread
        return app.exec()

    @classmethod
    def apply_icon(cls, app: QApplication) -> None:
        icon_path: Traversable = files(cls._IMAGES_RESOURCE).joinpath(cls._ICON_FILENAME)
        app.setWindowIcon(QIcon(str(icon_path)))

    @classmethod
    def apply_stylesheets(cls, app: QApplication) -> None:
        styling: StyleLoader = StyleLoader(cls._STYLESHEETS_RESOURCE)
        app.setStyleSheet(styling.bundle_styles())

    @staticmethod
    def apply_debug_stylesheet(app: QApplication) -> None:  # for debug purposes, draws layout boundaries
        app.setStyleSheet(app.styleSheet() + """
            * {
                border: 1px solid red;
            }
        """)
