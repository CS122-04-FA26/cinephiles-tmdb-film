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
    id: int
    title: str
    overview: str
    vote_average: float
