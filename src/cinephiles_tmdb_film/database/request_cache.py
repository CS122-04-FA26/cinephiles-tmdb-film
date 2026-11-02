"""
Project: cinephiles-tmdb-film
File: request_cache.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-24
"""

from __future__ import annotations

from pathlib import Path
from enum import StrEnum
from hashlib import sha256
from typing import Optional

import sqlite3

from sqlite3 import Connection
from pypika import Query, Table, Parameter, Column
from pypika.enums import SqlTypes

from cinephiles_tmdb_film.utils.constants import Project


class RequestCache:
    _HASH_ENCODING: str = "utf-8"

    class Columns(StrEnum):
        HASH = "HASH"  # SHA256 hash of the request
        REQUEST = "REQUEST"  # TMDB request as-sent
        PAYLOAD = "PAYLOAD"  # Valid response provided by TMDB

    def __init__(self, db_path: Path) -> None:
        """
        Constructs a new API request cache

        The backing database will be created automatically if it does not already exist

        :param db_path: Path to the SQLite database file
        """
        self.__db_path = db_path
        self.__db: Connection = self._init_database()

    def _init_database(self) -> Connection:
        # Creates or loads the database from the storage medium
        conn: Connection = sqlite3.connect(self.__db_path)
        conn.row_factory = sqlite3.Row  # allows easier referencing of columns
        query = (Query.create_table(Project.NAME)
            .if_not_exists()  # don't create table if it already is made
            .primary_key(self.Columns.HASH)
            .columns(
                Column(self.Columns.HASH, SqlTypes.VARCHAR.name, nullable = False),
                Column(self.Columns.REQUEST, SqlTypes.VARCHAR.name, nullable = False),
                Column(self.Columns.PAYLOAD, SqlTypes.VARCHAR.name, nullable = False)))
        conn.execute(query.get_sql())
        return conn

    def get(self, request: str) -> Optional[str]:
        """
        :param request: Request which is to be hashed and queried
        :return: Response payload corresponding to the request, if it was cached previously
        """
        hash_sha = sha256(request.encode(self._HASH_ENCODING)).hexdigest()  # sha256 hash string
        table: Table = Table(Project.NAME)
        query = (Query.from_(table)
             .select(self.Columns.PAYLOAD)
             .where(table[self.Columns.HASH] == Parameter("?")))  # substitution
        cursor = self.__db.execute(query.get_sql(), (hash_sha,))
        row = cursor.fetchone()  # guaranteed only to find one element, as hash is key (unique)
        return row[self.Columns.PAYLOAD] if row else None

    def set(self, request: str, payload: str) -> None:
        """
        :param request: Request which corresponds with the payload provided
        :param payload: Payload corresponding to the request provided
        """
        hash_sha = sha256(request.encode(self._HASH_ENCODING)).hexdigest()  # sha256 hash string
        table: Table = Table(Project.NAME)
        query = (Query.into(table)
            .columns(self.Columns.HASH, self.Columns.REQUEST, self.Columns.PAYLOAD)
            .insert(Parameter("?"), Parameter("?"), Parameter("?")))
        # PyPika only generates SQL, which does not include shorthand 'INSERT OR REPLACE'
        # Fortunately we can work around this with a string substitution call -- not ideal.
        sql = query.get_sql().replace("INSERT INTO", "INSERT OR REPLACE INTO", 1)  # '1' only swap once
        self.__db.execute(sql, (hash_sha, request, payload))  # insert row
        self.__db.commit()

    @property
    def path(self) -> Path:
        """
        :return: Absolute path to the database file
        """
        return self.__db_path

    # -------- Context Manager -------- #

    def close(self) -> None:
        """
        Closes the sqlite database connection

        Once closed, connection cannot be established again through the same instance
        """
        if self.__db: self.__db.close()

    # Context Manager: allow use of `with` statement to close connection
    def __enter__(self) -> RequestCache: return self
    def __exit__(self, _, __, ___) -> None: self.close()
