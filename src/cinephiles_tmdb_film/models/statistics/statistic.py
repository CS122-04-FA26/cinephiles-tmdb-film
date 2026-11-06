"""
Project: cinephiles-tmdb-film
File: statistic.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

from abc import ABC, abstractmethod
from typing import Self, Optional

from cinephiles_tmdb_film.models.data_model import Movie


class BaseStatistic(ABC):
    def __init__(self, min_samples: int) -> None:
        """
        :param min_samples: Sample size which must be met or exceeded before assessments can be queried
        """
        self._min_samples: int = min_samples
        self._samples: int = 0

    def get_message(self) -> Optional[str]:
        """
        Attempts to ascertain if a statistical assessment can be determined
        based on the accepted sample of user's preferred movie instances.

        In order for an assessment to be available, two conditions must be met:
        * The sample_size (`_samples`) must not be lower than minimum sample size (`_min_samples`)
        * In the implementation of the subclass, a statistical threshold must be met
        such that the accepted movies converge, allowing for a statistical assessment.

        :return: Assessment of a statistical convergence, if present, else None
        """
        return self._get_message() if self._samples >= self._min_samples else None

    @abstractmethod
    def accept(self, movie: Movie) -> None:
        """
        Accepts a movie into the overall statistic, updating its aggregate

        Statistics may require certain thresholds to be met before a
        meaningful assessment can be ascertained through `get_message`.
        Before said statistical thresholds, `get_message` may return `None`.

        Note: `self._samples` must be incremented if an accepted movie is valid.

        :param movie: Movie to be processed
        """
        pass

    @abstractmethod
    def _get_message(self) -> Optional[str]:  # see: `get_message`
        pass

    def __iadd__(self, other: Movie) -> Self:  # convenience dunder for accept(Movie)
        self.accept(other)
        return self
