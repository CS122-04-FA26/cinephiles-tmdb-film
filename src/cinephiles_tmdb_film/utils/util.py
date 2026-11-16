"""
Project: cinephiles-tmdb-film
File: util.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-11
"""

from random import Random
from typing import Any

from cinephiles_tmdb_film.utils.constants import SEED

RANDOM: Random = Random(SEED)  # thread-safe, used for all random calls

def require_percentage(value: float) -> float:
    if not (0 <= value <= 1):
        raise ValueError(f"expected percentage is not of domain [0, 1]: {value}")
    return value

def swap(lst: list, index_a: int, index_b: int) -> None:
    size: int = len(lst)
    if not (0 <= index_a < size): raise IndexError(f"Index out of range: {index_a}")
    if not (0 <= index_b < size): raise IndexError(f"Index out of range: {index_b}")
    element: Any = lst[index_a]
    lst[index_a] = lst[index_b]
    lst[index_b] = element
