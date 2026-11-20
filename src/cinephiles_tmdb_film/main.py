"""
Project: cinephiles-tmdb-film
File: main.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-23
"""

from sys import argv, stderr, exit

from cinephiles_tmdb_film.api.api_key import APIKey
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.ui.cinephiles_app import CinephilesApp


def initialize_tmdb_client() -> TMDBClient:
    def prompt() -> str:
        print("\nTMDB API v3 key is missing or invalid\n")
        return APIKey.prompt("Please input your TMDB API v3 Key: ")
    client: TMDBClient = TMDBClient(key_provider_cb = prompt)
    print("Verifying connection & authorization from TMDB API...")
    try:  # we need to be positive the API is working and responding to requests
        client.query("genre/movie/list")
        print("TMDB API connection verified successfully!")
    except Exception as e:
        print(f"fatal TMDB API initialization error: {e}", file = stderr)
        exit(1)  # either auth is wrong or API is invalid, both are fatal
    return client


def main(*args) -> None:  # entry-point
    # APIKey.clear()  # Note: un-comment this for the next run-time to reset your API key
    api: TMDBClient = initialize_tmdb_client()  # guaranteed configured & ready for queries
    exit_code: int = CinephilesApp.run(api, *args)
    api.close()
    exit(exit_code)


if __name__ == "__main__":
    main(*argv[1:])  # discard executable name (first param)
