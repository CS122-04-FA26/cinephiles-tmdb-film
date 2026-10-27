"""
Project: cinephiles-tmdb-film
File: main.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-23
"""

from sys import argv

from cinephiles_tmdb_film.api.api_key import APIKey

def init_api_key() -> None:
    api_key: APIKey = APIKey()
    key: str = api_key.prompt("TMDB")
    api_key.set(key)
    print(f"API Key Loaded: {key}")

def main(*args) -> None:  # entry-point
    # Temporary call to input your API key
    init_api_key()

if __name__ == "__main__":
    main(*argv[1:])
