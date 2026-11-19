"""
Project: cinephiles-tmdb-film
File: tmdb_client.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-24
"""

from typing import Optional, Callable

from requests import Response, Session

from cinephiles_tmdb_film.api.api_key import APIKey
from cinephiles_tmdb_film.utils.throttle import Throttle
from cinephiles_tmdb_film.utils.constants import JSO


class TMDBClient:
    _BASE_URL: str = "https://api.themoviedb.org/3"  # entry point for TMDB API
    _API_KEY_PARAM: str = "api_key"  # api key insert on requests
    _DEFAULT_MAX_REQUESTS_PER_SECS: int = 35  # API allows 40 requests per 1 second

    def __init__(self, api_key: Optional[str] = None,
                 key_provider_cb: Optional[Callable[[], str]] = None,
                 throttle: Optional[Throttle] = None) -> None:
        """
        :param api_key: (Optional) Initial TMDB API key
        :param key_provider_cb: (Optional) Callback to retrieve the user's API key, if needed
        :param throttle: (Optional) Throttle mediating frequency of requests
        """
        if api_key is not None:
            APIKey.set(api_key)
            self.__api_key: Optional[str] = api_key
        else: self.__api_key: Optional[str] = APIKey.get()
        self.__session: Session = Session()
        self.__key_provider_cb: Callable[[], str] = key_provider_cb or self._key_missing_cb
        self.__throttle: Throttle = throttle or self._create_default_throttle()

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
        APIKey.clear()

    def _regenerate_api_key(self, params: JSO) -> None:
        APIKey.clear()  # current key is useless
        key: str = self.__key_provider_cb()
        self.__api_key = key
        APIKey.set(key)
        params[self._API_KEY_PARAM] = key

    def _make_query(self, endpoint: str, params: Optional[JSO] = None) -> tuple[str, JSO, JSO]:
        url: str = f"{self._BASE_URL}/{endpoint.lstrip('/')}"  # leading slash would cause problems
        payload: JSO = { self._API_KEY_PARAM: self.__api_key }
        if params is not None: payload = params | payload
        kwargs: JSO = {
            "timeout": 10,
            "headers": { "Accept": "application/json" },  # only accept JSON
            "params": payload
        }
        return url, kwargs, payload

    def close(self) -> None:
        """
        Closes the request session
        """
        return self.__session.close()

    def _request(self, url: str, kwargs: JSO, fallback: Callable[[], Response]) -> Response:
        self.__throttle.tick()  # throttle api requests
        response: Response = self.__session.get(url, **kwargs)  # api call
        return fallback() if response.status_code == 401 else response  # unauthorized

    def query(self, endpoint: str, params: Optional[JSO] = None) -> JSO:
        """
        Performs a raw API query to TMDB

        Formal endpoints are not provided by this class, and should instead be called through TMDBGateway.
        If the request is unauthorized, the client will attempt to request an API key from its callback.

        :param endpoint: API endpoint to be queried
        :param params: (Optional) Parameters to be included in the request
        :return: JSON response payload
        """
        url, kwargs, params = self._make_query(endpoint, params)
        def renew_request() -> Response:  # fallback in case of 401
            self._regenerate_api_key(params)
            return self._request(url, kwargs, self._invalid_key_cb)
        response: Response = self._request(url, kwargs, renew_request)
        response.raise_for_status()
        return response.json()

    def _create_default_throttle(self) -> Throttle:
        return Throttle.Builder().add(
            self._DEFAULT_MAX_REQUESTS_PER_SECS, 1).build()

    @staticmethod
    def _key_missing_cb() -> str:  # allows program to load and defer API key request for later
        raise RuntimeError("API key does not exist or is invalid, and no callback was provided")

    @staticmethod
    def _invalid_key_cb() -> Response:  # cannot recover if user's new key is invalid as well
        raise PermissionError("API key unauthorized after renewal")
