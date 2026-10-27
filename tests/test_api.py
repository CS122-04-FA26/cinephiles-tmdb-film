
import unittest

from typing import Optional, Callable

from cinephiles_tmdb_film.api.api_key import APIKey
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient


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
        self.assertRaises(RuntimeError, api.get_movie_details, 5)

    # this test requires API key to be in your keyring
    def test_valid_api(self) -> None:
        api: TMDBClient = TMDBClient()
        info: dict = api.get_movie_details(550)
        self.assertEqual("Fight Club", info["title"])
