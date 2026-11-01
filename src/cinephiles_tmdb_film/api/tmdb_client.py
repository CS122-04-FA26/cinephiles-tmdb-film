"""
Project: cinephiles-tmdb-film
File: tmdb_client.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-24
"""

import requests

from requests import Response

from typing import Any, Optional, Callable

from cinephiles_tmdb_film.api.api_key import APIKey


class TMDBClient:
    _BASE_URL: str = "https://api.themoviedb.org/3"  # entry point for TMDB API
    _API_KEY_PARAM: str = "api_key"  # api key insert on requests

    def __init__(self, api_key: Optional[str] = None,
                 key_provider_cb: Optional[Callable[[], str]] = None) -> None:
        """
        :param api_key: (Optional) Initial TMDB API key
        :param key_provider_cb: (Optional) Callback to retrieve the user's API key, if needed
        """
        self.__keyring: APIKey = APIKey()
        if api_key is not None:
            self.__keyring.set(api_key)
            self.__api_key: Optional[str] = api_key
        else: self.__api_key: Optional[str] = self.__keyring.get()
        self.__key_provider_cb: Callable[[], str] = key_provider_cb or self.__default_key_cb

    # -------- API Key Methods -------- #

    def api_key_callback(self, cb: Callable[[], str]) -> None:
        """
        :param cb: Callback to retrieve an API key, if current key is invalid or missing
        """
        self.__key_provider_cb = cb

    def purge_api_key(self) -> None:
        """
        Redacts the current API key. Further requests will use the callback.
        """
        self.__api_key = None
        self.__keyring.clear()

    def __regenerate_api_key(self, params: dict[str, Any]) -> None:
        key: str = self.__key_provider_cb()
        self.__api_key = key
        self.__keyring.set(key)
        params[self._API_KEY_PARAM] = key

    @staticmethod
    def __default_key_cb() -> str:  # allows program to load and defer API key request for later
        raise RuntimeError("API key does not exist or is invalid, and no callback was provided")

    def query(self, endpoint: str, params: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """
        Performs a raw API query to TMDB

        Formal endpoints are not provided by this class, and should instead be called through TMDBGateway.
        If the request is unauthorized, the client will attempt to request an API key from its callback.

        :param endpoint: API endpoint to be queried
        :param params: (Optional) Parameters to be included in the request
        :return: JSON response payload
        """
        payload: dict[str, Any] = { self._API_KEY_PARAM: self.__api_key }
        if params is not None: payload = params | payload
        kwargs: dict[str, Any] = {
            "timeout": 10,
            "headers": { "Accept": "application/json" },  # only accept JSON
            "params": payload
        }

        url: str = f"{self._BASE_URL}/{endpoint.lstrip('/')}"  # leading slash would cause problems
        response: Response = requests.get(url, **kwargs)  # api call
        if response.status_code == 401:  # unauthorized
            self.__keyring.clear()
            self.__regenerate_api_key(payload)
            response = requests.get(url, **kwargs)
            if response.status_code == 401:
                raise PermissionError("API key unauthorized after renewal")

        response.raise_for_status()
        return response.json()
