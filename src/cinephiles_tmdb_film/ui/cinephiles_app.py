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


class CinephilesApp:
    @classmethod
    def run(cls, api: TMDBClient, *args) -> int:
        """
        Runs & displays the GUI window, holding the thread until closed

        :param api: TMDB API client instance
        :param args: Command line arguments
        :return: GUI exit status code
        """
        app: QApplication = QApplication(list(args))
        app.setStyleSheet(app.styleSheet() + """
            * {
                border: 1px solid red;
            }
        """)  # for debug purposes, draws layout boundaries

        worker: FeedWorker = FeedWorker(api)
        window: MainWindow = MainWindow(worker)
        window.show()
        # window.start()  # begins the worker thread
        return app.exec()
