
import unittest

from typing import Optional, Callable
from pathlib import Path

from cinephiles_tmdb_film.api.api_key import APIKey
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.utils.constants import Project


class TestTMDBAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.api_key: APIKey = APIKey()
        self.old_key: Optional[str] = self.api_key.get()

    def tearDown(self) -> None:
        if self.old_key is not None:
            self.api_key.set(self.old_key)
        else: self.api_key.clear()

    def test_set_keyring(self) -> None:
        self.api_key.set("set")
        self.assertEqual("set", self.api_key.get())

    def test_fetch_keyring(self) -> None:
        f: Callable[[], str] = lambda: "fetch"
        self.api_key.set("initial")
        self.assertEqual("initial", self.api_key.fetch(f))
        self.api_key.clear()
        self.assertIsNone(self.api_key.get())
        self.assertEqual("fetch", self.api_key.fetch(f))

    def test_api_401(self) -> None:
        api: TMDBClient = TMDBClient("ThisIsAnInvalidKey")
        self.assertRaises(RuntimeError, api.query, "movie/5")

    # this test requires API key to be in your keyring
    def test_valid_api(self) -> None:
        api: TMDBClient = TMDBClient()
        info: dict = api.query("movie/550")
        self.assertEqual("Fight Club", info["title"])


class TestTMDBGateway(unittest.TestCase):
    def setUp(self) -> None:
        self.api_key: APIKey = APIKey()
        self.db_path: Path = Project.cache_root() / "TestTMDBGateway.db"
        self.client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(self.client, self.db_path)
        self.old_key: Optional[str] = self.api_key.get()

    def tearDown(self) -> None:
        self.gateway.close()
        self.db_path.unlink(missing_ok = True)  # cleanup
        if self.old_key is not None:  # in case we swap out the api key
            self.api_key.set(self.old_key)

    def test_caching_ability(self) -> None:
        movie_id: int = 120  # lord of the rings: fellowship
        payload: dict[str, Any] = self.gateway.get_movie_details(movie_id)
        self.assertIn("Lord of the Rings", payload["title"])
        self.client.purge_api_key()  # after this, further api requests will throw exceptions
        cached: dict[str, Any] = self.gateway.get_movie_details(movie_id)
        self.assertEqual(payload, cached)
