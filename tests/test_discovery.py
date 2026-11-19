
import unittest

from pathlib import Path
from itertools import islice as take

from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.database.favorites import FavoritesRepository
from cinephiles_tmdb_film.feed.discovery import DiscoveryPool
from cinephiles_tmdb_film.utils.constants import Project
from cinephiles_tmdb_film.utils.util import RANDOM


class TestDiscovery(unittest.TestCase):
    def setUp(self):  # testing this module is difficult because TMDB internals change constantly
        test_seed: int = 41931831012
        RANDOM.seed(test_seed)
        self.test_name: str = "TestDiscovery"
        self.db_path: Path = Project.cache_root() / f"{self.test_name}.db"
        self.fav_path: Path = Project.storage_root() / f"{self.test_name}.json"
        self.client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(self.client, self.db_path)
        self.favorites: FavoritesRepository = FavoritesRepository(self.test_name)
        self.pool: DiscoveryPool = DiscoveryPool(self.gateway, self.favorites)

    def tearDown(self) -> None:
        self.client.close()
        self.gateway.close()
        self.db_path.unlink(missing_ok = True)
        self.fav_path.unlink(missing_ok = True)

    def test_discovery_1(self) -> None:
        self.assertFalse(self.pool.healthy)
        self.assertFalse(self.pool.full)
        while not self.pool.healthy:
            self.pool.fill()
        movie_ids: list[int] = list(take(self.pool.pour(), 100))
        self.assertEqual(len(set(movie_ids)), len(movie_ids))
