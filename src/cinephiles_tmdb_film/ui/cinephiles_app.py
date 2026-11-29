"""
Project: cinephiles-tmdb-film
File: cinephiles_app.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from PySide6.QtWidgets import QApplication

from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.ui.frames.main_window import MainWindow
from cinephiles_tmdb_film.feed.thread import FeedWorker
from cinephiles_tmdb_film.ui.resources.styles.style_loader import StyleLoader


class CinephilesApp:
    _STYLESHEET_RESOURCE: str = "cinephiles_tmdb_film.ui.resources.styles"  # location of stylesheets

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
        if cls._DEBUG_STYLING:
            cls.apply_debug_stylesheet(app)
        else: cls.apply_stylesheets(app)

        worker: FeedWorker = FeedWorker(api)
        window: MainWindow = MainWindow(worker)
        window.show()
        window.start()  # begins the worker thread
        return app.exec()

    @classmethod
    def apply_stylesheets(cls, app: QApplication) -> None:
        styling: StyleLoader = StyleLoader(cls._STYLESHEET_RESOURCE)
        app.setStyleSheet(styling.bundle_styles())

    @staticmethod
    def apply_debug_stylesheet(app: QApplication) -> None:
        app.setStyleSheet(app.styleSheet() + """
            * {
                border: 1px solid red;
            }
        """)  # for debug purposes, draws layout boundaries
