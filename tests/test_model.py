
import unittest

from pathlib import Path

from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.utils.constants import Project


class TestDataClass(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path: Path = Project.cache_root() / "TestDataClass.db"
        client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(client, self.db_path)

    def tearDown(self) -> None:
        self.gateway.close()
        self.db_path.unlink(missing_ok = True)

    def test_data_class_movies(self) -> None:
        response = self.gateway.get_movie_details(27205)  # Inception
        self.assertIn("Inception", response["title"])
