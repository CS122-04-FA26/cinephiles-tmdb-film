"""
Project: cinephiles-tmdb-film
File: test_live.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-25
"""

import os
import unittest
from collections import defaultdict

from typing import Mapping, Sequence, Optional

from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.models.favorites_manager import FavoritesManager
from cinephiles_tmdb_film.models.statistics.metrics.runtime_stat import RuntimeStatistic
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic

from cinephiles_tmdb_film.utils.util import plot_weights
from cinephiles_tmdb_film.models.data_model import Movie


# These tests use the actual user's favorites data, so require opt-in
@unittest.skipUnless(os.getenv("PERFORM_LIVE_TEST") == "1", "explicit opt-in")
class TestLive(unittest.TestCase):
    def setUp(self) -> None:
        self.client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(self.client)
        self.favorites: FavoritesManager = FavoritesManager(self.gateway)
        self.stats: Mapping[type[BaseStatistic], BaseStatistic] = self.favorites.create_statistics()
        if (breakdown := self.format_movies(list(self.favorites), 3)) is not None:
            print(breakdown)
        print("TEST START")

    def tearDown(self) -> None:
        print("TEST END")
        self.client.close()
        self.gateway.close()

    def init_stats(self, *stats: type[BaseStatistic]) -> list[BaseStatistic]:
        filtered: list[BaseStatistic] = [
            s for stat in set(stats)
            if (s := self.stats.get(stat)) is not None
        ]
        for stat in filtered:
            for movie in self.favorites:
                stat += movie
        return filtered

    @staticmethod
    def movie_label(movie: Movie) -> str:
        year: str = (movie.release_date or str())[:4]
        return f"{movie.title} ({year})" if year.isdigit() else movie.title

    @classmethod
    def format_movies(cls, movies: Sequence[Movie], columns: int, gap: int = 2) -> Optional[str]:
        if columns <= 0: raise ValueError(f"columns must be positive: {columns}")
        labels: list[str] = [ cls.movie_label(m) for m in movies ]
        if not labels: return None
        width: int = max(map(len, labels)) + gap  # all columns have save width allowance
        buckets: defaultdict[int, list[str]] = defaultdict(list)
        for i in range(len(labels)):
            buckets[i // columns].append(labels[i])
        rows: list[str] = [
            "".join(f"{label:<{width}}" for label in bucket)
            for bucket in buckets.values()
        ]
        return f"Total Films: {len(labels)}\n" + "\n".join(rows)

    def test_live_stats_graphs(self) -> None:
        from cinephiles_tmdb_film.models.statistics.metrics.runtime_stat import _RuntimeBucket
        from collections import defaultdict
        runtimes: defaultdict[_RuntimeBucket, list[Movie]] = defaultdict(list)
        for movie in self.favorites:
            for bucket in reversed(list(_RuntimeBucket)):
                bucket: _RuntimeBucket
                if movie.runtime >= bucket.lower_bound:
                    runtimes[bucket].append(movie)
                    break
        for bucket, movies in runtimes.items():
            print(bucket)
            for movie in movies:
                print(f"\t{movie.title}")
        for stat in self.init_stats(RuntimeStatistic):
            stat: RuntimeStatistic
            self.assertTrue(plot_weights(stat._proportions(), stat.title))

    @staticmethod
    def plot_weights(elements: Mapping[Any, int | float], title: str, top_n: int = 8) -> bool:
        import matplotlib.pyplot as plt
        if top_n <= 0 or not elements: return False

        ordered: list[tuple[Any, int | float]] = sorted(elements.items(), key = lambda kv: kv[1], reverse = True)
        if ordered[-1][1] < 0: raise ValueError(f"weights cannot be negative: {ordered[-1]}")

        total: float = sum(count for _, count in elements.items())
        if total <= 0: return False
        top: list[tuple[Any, int | float]] = ordered[:top_n]

        labels: list[str] = [str(key) for key, _ in top]
        weights: list[float] = [round(100 * float(count) / total, 1) for _, count in top]

        fig_size: tuple[float, float] = (10.0, max(4.0, len(labels) * 0.35))  # scale dynamically
        _, ax = plt.subplots(figsize = fig_size)
        ax.bar(labels[::-1], weights[::-1])  # reverse data
        ax.set_ylabel("Share (%)")
        ax.set_title(title)
        plt.tight_layout()
        plt.show()
        return True

