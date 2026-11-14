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

from cinephiles_tmdb_film.utils.constants import Project


class APIKey:
    _USERNAME: str = "api_key"  # keyring requires a service & username

    _API_KEY_PROMPT: str = "Enter your API Key: "

    @classmethod
    def get(cls) -> Optional[str]:
        """
        :return: API key, if it exists, stored in the user's OS keychain
        """
        return keyring.get_password(Project.NAME, cls._USERNAME)

    @classmethod
    def set(cls, key: str) -> None:
        """
        :param key: API key to be stored in the user's OS keychain
        """
        keyring.set_password(Project.NAME, cls._USERNAME, cls._clean_key(key))

    @classmethod
    def clear(cls) -> None:
        """
        Removes the API key, if it exists, from the user's OS keychain
        """
        try: keyring.delete_password(Project.NAME, cls._USERNAME)
        except keyring.errors.KeyringError: pass

    @classmethod
    def fetch(cls, fetcher: Callable[[], str]) -> str:
        """
        Retrieves the API key, if it exists, from the user's OS keychain.
        If it does not exist, fetch it from the callback, and save it.

        :param fetcher: Callback function which prompts the user's API key
        :return: Retrieved or newly-fetched API key
        """
        if (key := cls.get()) is not None: return key
        keyring.set_password(Project.NAME, cls._USERNAME, key := cls._clean_key(fetcher()))
        return key

    @classmethod
    def prompt(cls, prompt_msg: Optional[str] = None) -> str:
        """
        Note: getpass will disguise the input string on the console

        :param prompt_msg: (Optional) Message to be prompted to the user
        :return: User-provided API key from the command line
        """
        msg: str = cls._API_KEY_PROMPT if prompt_msg is None else prompt_msg.strip()
        while not (key := getpass(msg).strip()):  # reject until valid
            print("API key must not be empty")
        return key

    @staticmethod
    def _clean_key(key: str) -> str:
        if not (key := key.strip()):
            raise ValueError("API key must not be empty")
        return key
