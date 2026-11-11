"""
Project: cinephiles-tmdb-film
File: util.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-11
"""

def require_percentage(value: float) -> float:
    if not (0 <= value <= 1):
        raise ValueError(f"expected percentage is not of domain [0, 1]: {value}")
    return value