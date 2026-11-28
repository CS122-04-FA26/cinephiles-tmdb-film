"""
Project: cinephiles-tmdb-film
File: data_model.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-03
"""

from typing import Self, Any
from dataclasses import dataclass, fields

from cinephiles_tmdb_film.utils.constants import JSO


@dataclass
class DataModel:
    @classmethod
    def from_dict(cls, jso: dict[str, Any]) -> Self:
        """
        Converts a JSON object into a dataclass instance

        Future dataclasses can extend DataModel to gain this convenience method

        :param jso: JSON object
        :return: Dataclass instance of the same class this function belongs to
        """
        # Convert expected dataclass members to strings
        members: set[str] = { f.name for f in fields(cls) }
        # Reject all key/pairs which are not attributes of the dataclass
        filtered: dict[str, str] = { k: v for k, v in jso.items() if k in members }
        return cls(**filtered)  # construct dataclass instance by key: value pairs


@dataclass
class Movie(DataModel):
    id: int  # unique id assigned by TMDB
    title: str
    runtime: int  # in minutes
    overview: str  # paragraph description about the film
    vote_average: float  # TMDB user ratings (TODO: figure out Rotten Tomatoes endpoint)
    vote_count: int  # TMDB user rating count (note: disregard low vote counts)
    budget: int  # cost of the movie in USD  (note: do zero checks, not always available)
    revenue: int  # revenue of the movie in USD  (note: do zero checks, not always available)
    release_date: str  # YYYY-MM-DD string format
    original_language: str  # ISO 639-1 language code (e.g. "fr", "ko")
    genres: list[JSO]  # "genres [ { "id": int, "name": str } ]
    credits: dict[str, list[JSO]]  # "credits" { "cast": list[JSO], "crew": list[JSO] }
    keywords: dict[str, JSO]  # "keywords" { "keywords": list[JSO] }
    poster_path: str  # (e.g. "/path_to_poster.jpg") e.x. usage: https://image.tmdb.org/t/p/w500/poster_path
