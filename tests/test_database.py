
import unittest

from typing import Final, Optional
from pathlib import Path
from hashlib import sha256

from cinephiles_tmdb_film.database.request_cache import RequestCache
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
        faux_hash: str = self.hash_sha_256(faux_request)
        faux_response: str = "Cat.png"
        self.db.set(faux_request, faux_response)
        response: Optional[str] = self.db.get(faux_hash)
        self.assertIsNotNone(response)
        self.assertEqual(faux_response, response)

    def test_not_found(self) -> None:
        v: Optional[str] = self.db.get("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        self.assertIsNone(v)

    def test_reuse(self) -> None:
         self.db.close()
         with self.assertRaises(Exception):  # cannot modify after closing
             self.db.set("Pandas", "Elephants")
