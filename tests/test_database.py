
import unittest

from typing import Final, Optional
from pathlib import Path

from cinephiles_tmdb_film.database.request_cache import RequestCache
from cinephiles_tmdb_film.database.favorites import FavoritesRepository
from cinephiles_tmdb_film.utils.constants import Project


class TestDatabase(unittest.TestCase):
    DB_FILENAME: Final[str] = "test_cache.db"

    def setUp(self) -> None:
        self.db_path: Path = Project.cache_root() / self.DB_FILENAME
        self.db: RequestCache = RequestCache(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.db_path.unlink(missing_ok = True)  # get rid of the test database

    @staticmethod
    def hash_sha_256(raw: str) -> str:
        hash_sha = sha256(raw.encode("utf-8"))
        return hash_sha.hexdigest()  # sha256 hash string

    def test_set_and_get(self) -> None:
        faux_request: str = "https://google.com/search/?cats=true"
        faux_response: str = "Cat.png"
        self.db.set(faux_request, faux_response)
        response: Optional[str] = self.db.get(faux_request)
        self.assertIsNotNone(response)
        self.assertEqual(faux_response, response)

    def test_not_found(self) -> None:
        v: Optional[str] = self.db.get("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        self.assertIsNone(v)

    def test_reuse(self) -> None:
         self.db.close()
         with self.assertRaises(Exception):  # cannot modify after closing
             self.db.set("Pandas", "Elephants")


class TestFavoritesRepository(unittest.TestCase):
    JSON_FILE_STEM: str = "TestFavoritesRepository"

    def setUp(self) -> None:
        self.movies: FavoritesRepository = FavoritesRepository(self.JSON_FILE_STEM)

    def tearDown(self) -> None:
        self.movies.path.unlink(missing_ok = True)

    def test_singleton(self) -> None:
        self.movies.add(55)
        self.assertIn(55, self.movies)
        for i in range(10):
            self.movies = FavoritesRepository(self.JSON_FILE_STEM)
        self.assertIn(55, self.movies)

    def test_add_movies(self) -> None:
        control: set[int] = set()
        nums: list[int] = [ 5928, 1029, 333, 5019, 9832 ]
        for num in nums:
            control.add(num)
            self.assertNotIn(num, self.movies)
            self.movies.add(num)
            self.assertIn(num, self.movies)
            self.assertSetEqual(control, set(self.movies))
            for n in control:
                self.assertIn(str(n), self.movies.path.read_text())

    def test_movie_loading(self) -> None:
        control: set[int] = { 9999, 8888, 7777 }
        for e in control: self.movies.add(e)
        FavoritesRepository._instance = None  # damage the class (violates encapsulation)
        # When next constructed, the class should load movie ids from the storage medium
        self.movies = FavoritesRepository(self.JSON_FILE_STEM)
        for e in control:
            self.assertIn(e, self.movies)
