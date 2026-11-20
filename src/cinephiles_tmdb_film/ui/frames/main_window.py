"""
Project: cinephiles-tmdb-film
File: main_window.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QFrame

from cinephiles_tmdb_film.ui.frames.banner import Banner
from cinephiles_tmdb_film.utils.constants import Project


class CinephilesWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(Project.NAME)
        self.setMinimumSize(800, 600)
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.favorites = set()
        self.movies = [
            "Inception",
            "The Dark Knight",
            "Interstellar",
            "Parasite",
            "The Godfather",
            "Get Out",
            "Spirited Away",
            "The Grand Budapest Hotel",
        ]

        self.selected_label = QLabel("Select the movie you prefer")
        self.selected_label.setAlignment(Qt.AlignCenter)
        self.selected_label.setStyleSheet("font-size: 20px; padding: 15px;")

        movie_grid = QGridLayout()

        for index, movie in enumerate(self.movies):
            movie_button = QPushButton(movie)
            movie_button.setMinimumSize(180, 180)
            movie_button.setStyleSheet("""
                QPushButton {
                    font-size: 16px;
                    background-color: #eeeeee;
                    border: 1px solid #999999;
                    border-radius: 8px;
                }

                QPushButton:hover {
                    background-color: #d6eaff;
                }
            """)

            movie_button.clicked.connect(
                lambda checked=False, title=movie: self.movie_selected(title)
            )

            row = index // 4
            column = index % 4
            movie_grid.addWidget(movie_button, row, column)

        central_widget = QFrame()
        layout = QVBoxLayout(central_widget)

        self.__banner: Banner = Banner(central_widget)
        layout.addWidget(self.__banner)

        title = QLabel("What movie would you rather watch?")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 26px; font-weight: bold; padding: 20px;")

        layout.addWidget(title)
        layout.addLayout(movie_grid)
        layout.addWidget(self.selected_label)

        self.setCentralWidget(central_widget)
        self.connect_signals()

    def connect_signals(self) -> None:
        self.__banner.minimize_requested.connect(self.showMinimized)
        self.__banner.close_requested.connect(self.close)

    def movie_selected(self, movie_title):
        self.selected_label.setText(f"You selected: {movie_title}")
        print(f"Selected movie: {movie_title}")
        self.favorites.add(movie_title)
        self.__banner.set_picked_count(len(self.favorites))
