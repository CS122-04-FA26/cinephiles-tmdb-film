"""
Project: cinephiles-tmdb-film
File: api_key.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-10-25
"""

import keyring

from typing import Optional, Callable
from getpass import getpass

from cinephiles_tmdb_film.utils.constants import APPLICATION_NAME

class APIKey:
    __USERNAME: str = "api_key"  # keyring requires a service & username
    __API_KEY_PROMPT_FMT: str = "Enter your {}API Key: "

    def get(self) -> Optional[str]:
        """
        :return: API key, if it exists, stored in the user's OS keychain
        """
        return keyring.get_password(APPLICATION_NAME, self.__USERNAME)

    def set(self, key: str) -> None:
        """
        :param key: API key to be stored in the user's OS keychain
        """
        keyring.set_password(APPLICATION_NAME, self.__USERNAME, key)

    def clear(self) -> None:
        """
        Removes the API key, if it exists, from the user's OS keychain
        """
        try: keyring.delete_password(APPLICATION_NAME, self.__USERNAME)
        except keyring.errors.PasswordNotFoundError: pass

    def fetch(self, fetcher: Callable[[], str]) -> str:
        """
        Retrieves the API key, if it exists, from the user's OS keychain.
        If it does not exist, fetch it from the callback, and save it.

        :param fetcher: Callback function which prompts the user's API key
        :return: Retrieved or newly-fetched API key
        """
        if (key := self.get()) is not None:
            return key
        self.set(key := fetcher())
        return key

    @classmethod
    def prompt(cls, key_name: Optional[str] = None) -> str:
        prefix: str = f"{key_name.strip()} " if key_name else ""
        return getpass(cls.__API_KEY_PROMPT_FMT.format(prefix))
