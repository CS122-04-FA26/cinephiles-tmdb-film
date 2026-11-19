
import unittest

from pathlib import Path

from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.utils.constants import Project, JSO
from cinephiles_tmdb_film.models.data_model import Movie


class TestDataClass(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path: Path = Project.cache_root() / "TestDataClass.db"
        self.client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(self.client, self.db_path)

    def tearDown(self) -> None:
        self.client.close()
        self.gateway.close()
        self.db_path.unlink(missing_ok = True)

    def test_data_class_movies(self) -> None:
        response: JSO = self.gateway.get_movie_details(27205)  # Inception
        self.assertIn("Inception", response["title"])
        mov: Movie = Movie.from_dict(response)
        self.assertEqual(27205, mov.id)
        self.assertEqual("Inception", mov.title)
        self.assertIn("idea", mov.overview)
        self.assertGreater(mov.vote_average, 0)

    def test_movie_credits(self) -> None:
        response: JSO = self.gateway.get_movie_details(210577)  # Gone Girl
        mov: Movie = Movie.from_dict(response)
        director: JSO = next((p for p in mov.credits["crew"]
                              if p["job"] == "Director"), None)
        self.assertEqual("David Fincher", director["name"])

    def test_data_class_empty(self) -> None:
        self.assertRaises(TypeError, Movie.from_dict, { })
