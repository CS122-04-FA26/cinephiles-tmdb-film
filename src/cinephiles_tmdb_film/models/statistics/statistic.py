"""
Project: cinephiles-tmdb-film
File: statistic.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-06
"""

import heapq as heap

from bisect import bisect_right as binary_search
from abc import ABC, abstractmethod
from typing import Self, Optional, Generic, TypeVar, Mapping, Iterable, final
from enum import Enum
from collections import Counter
from itertools import islice as take

from cinephiles_tmdb_film.models.data_model import Movie
from cinephiles_tmdb_film.utils.util import require_percentage, percentage


class BaseStatistic(ABC):
    def __init__(self, title: str, min_samples: int) -> None:
        """
        :param title: Subject name of what the statistic is measuring
        :param min_samples: Sample size which must be met or exceeded before assessments can be queried
        """
        self._title: str = title
        self._min_samples: int = min_samples
        self._samples: int = 0  # direct subclasses must mutate this value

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

        Note: `self._samples` must be incremented by one if said sample is
        valid, unless otherwise handled by a subclass of `BaseStatistic`.

        :param movie: Movie to be processed
        """
        pass

    @property
    def title(self) -> str:
        """
        :return: Subject name of what the statistic is measuring
        """
        return self._title

    @abstractmethod
    def _get_message(self) -> Optional[str]:  # see: `get_message`
        pass

    def __iadd__(self, other: Movie) -> Self:  # convenience dunder for accept(Movie)
        self.accept(other)
        return self


_K = TypeVar("_K")  # some key to be counted


class CountingStatistic(BaseStatistic, Generic[_K]):  # had to rewrite same class over and over, so subclass was made
    _DEFAULT_DOMINANCE_THRESHOLD: float = percentage(30)
    _DEFAULT_SEPARATION_THRESHOLD: float = percentage(15)

    def __init__(self, title: str, min_samples: int,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None) -> None:
        """
        :param title: Subject name of what the statistic is measuring
        :param min_samples: Sample size which must be met or exceeded before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        """
        super().__init__(title, min_samples)
        self._counters: Counter[_K] = Counter()
        self._dominance_thresh: float = self._DEFAULT_DOMINANCE_THRESHOLD \
            if dominance_thresh is None else require_percentage(dominance_thresh)
        self._separation_thresh: float = self._DEFAULT_SEPARATION_THRESHOLD \
            if separation_thresh is None else require_percentage(separation_thresh)

    @abstractmethod
    def _weights(self, movie: Movie) -> Optional[Mapping[_K, float]]:
        """
        Translates a movie into updating of the internal counters

        Incrementing multiple keys per movie is possible by providing multiple keys.
        The counting of each key can be individually tweaked with weighted values (deltas).

        Discarding of samples is signified by an empty map or None

        :param movie: Movie to be accepted
        :return: Which keys to increment & how much weight to increment/decrement by, or None
        """
        pass

    @abstractmethod
    def _format_message(self, converged_key: _K) -> str:
        """
        :param converged_key: Dominant key of the set
        :return: Formatted string, passed to `get_message`
        """
        pass

    def accept(self, movie: Movie) -> None:  # _sample incrementation handled automatically
        weights: Optional[Mapping[_K, float]] = self._weights(movie)
        # None or empty weights indicate sample is not good enough to be accepted
        if not weights: return
        self._samples += 1
        self._counters.update(weights)  # update by weights

    def _baseline(self, key: _K) -> float:
        """
        Overridable method to allow for key proportions to have custom scaling

        Invariant: Baselines of keys must never return zero

        :param key: Key corresponding to its counter instance
        :return: Non-zero reciprocal scalar applied to the key's counter
        """
        return 1.0

    def _proportions(self) -> Mapping[_K, float]:
        """
        For all keys, applies baseline & computes proportioned shares

        First, key's scores are divided by `self._baseline(key)`,
        then each key is associated with its percentage share of the total sum.
        Returns an empty mapping if the statistic has no data or the total is 0.

        :return: Mapping from each key to its normalized share of the total baseline-adjusted score
        """
        scores: dict[_K, float] = { k: v / self._baseline(k) for k, v in self._counters.items() }
        total_score: float = sum(scores.values())
        if total_score == 0: return dict()  # DIV/0 protection
        return { k: v / total_score for k, v in scores.items() }

    def _get_message(self) -> Optional[str]:
        winner: Optional[_K] = self.find_convergence(
            self._proportions(), self._dominance_thresh, self._separation_thresh)
        if winner is None: return None
        return self._format_message(winner)  # defer format to subclasses

    @staticmethod
    def find_convergence(proportions: Mapping[_K, float],
                         dominance_thresh: float, separation_thresh: float) -> Optional[_K]:
        """
        :param proportions: Proportions of the total score (after baseline) each key occupies
        :param dominance_thresh: Total sample% share the 1st place key must have for convergence
        :param separation_thresh: Total sample% gap 1st & 2nd place keys must have for convergence
        :return: Key in which the scores converge onto as the dominant key of the set
        """
        if not proportions: return None  # no data
        if len(proportions) == 1: return next(iter(proportions))  # one element is automatically dominant
        first, second = heap.nlargest(2, proportions, key = lambda k: proportions[k])  # grab the two leaders
        prop_first: float = proportions[first]
        if prop_first < dominance_thresh: return None  # 1st place is not dominant enough
        prop_second: float = proportions[second]
        if (prop_first - prop_second) < separation_thresh: return None  # 1st place does not gap 2nd place enough

        return first


class DecayedStatistic(CountingStatistic[_K]):
    _DEFAULT_DECAY_FACTOR: float = percentage(50)  # each score drops half in value of the last

    # When True: element's weights becomes the proportional share of the total sum of key's elements weights
    # When False: element's weights are added as-is, potentially exceeding a total influx of 1.0 score per key
    _NORMALIZE_PER_KEY = False  # set true to scale down element weights by how many elements there are, proportionally

    def __init__(self, title: str, min_samples: int,
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None,
                 decay_factor: Optional[float] = None, max_elements: Optional[int] = None) -> None:
        """
        :param title: Subject name of what the statistic is measuring
        :param min_samples: Sample size which must be met or exceeded before assessments can be queried
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        :param decay_factor: (Optional) Exponential rate of decay of subsequent elements (default: half)
        :param max_elements: (Optional) Maximum number of elements to be scored (default: unlimited)
        """
        super().__init__(title, min_samples, dominance_thresh, separation_thresh)
        self._decay_factor: float = self._DEFAULT_DECAY_FACTOR if\
            decay_factor is None else require_percentage(decay_factor)
        if max_elements is not None and max_elements <= 0:
            raise ValueError(f"max elements must be positive: {max_elements}")
        self._max_elements: Optional[int] = max_elements

    @abstractmethod
    def _elements(self, key: _K) -> Iterable[Optional[_K]]:
        """
        Translates a given key into multiple elements

        This is to be used on each key, expanding one key into many scored elements.
        The rank of each element is important, and dictates how the weight is scored.
        Elements which are iterated earlier are weighted more significantly.
        To disable scoring based on rank, override the method: _rank_score
        To ignore an element while preserving rank order of the set, include in iteration: None
        To reject a key and prevent all scoring taking place from it, return: None

        :param movie: Key to be expanded into elements
        :return: Expanded elements from the key, or None
        """
        pass

    def _rank_score(self, rank: int) -> float:
        """
        Dictates the score for each subsequent element of each key

        :param rank: Element's index in the key's elements iterable
        :return: Adjusted score of an element of a key by its index
        """
        return self._decay_factor ** rank

    @final
    def _weights(self, key: _K) -> Optional[Mapping[_K, float]]:  # translates one key into weights of elements
        elements: Optional[Iterable[_K]] = self._elements(key)
        if not elements: return None  # discard key
        if self._max_elements is not None:
            elements = take(elements, self._max_elements)  # limit number of elements
        weights: dict[_K, float] = dict()
        for index, e in enumerate(elements):
            if e is not None and e not in weights:  # skip None & duplicate elements
                weights[e] = self._rank_score(index)
        if not weights: return None  # all elements were None
        if self._NORMALIZE_PER_KEY:
            total: float = sum(weights.values())
            return { k: w / total for k, w in weights.items() }  # proportional shares
        return weights  # basic scores


class BucketEnum(Enum):
    def __init__(self, lower_bound: float, display_name: str) -> None:
        """
        :param lower_bound: Lower domain for keys to be placed into the bucket
        :param display_name: String representation of the bucket, to be used on `get_message`
        """
        self.lower_bound: float = lower_bound
        self.display_name: str = display_name


_B = TypeVar("_B", bound = BucketEnum)


class BucketedStatistic(CountingStatistic[_B]):
    def __init__(self, title: str, min_samples: int, buckets: Iterable[_B],
                 dominance_thresh: Optional[float] = None, separation_thresh: Optional[float] = None) -> None:
        """
        :param title: Subject name of what the statistic is measuring
        :param min_samples: Sample size which must be met or exceeded before assessments can be queried
        :param buckets: Bucket enum class (or any iterable of buckets); each needs `lower_bound` & `display_name`
        :param dominance_thresh: (Optional) Total sample% share the 1st place key must have for convergence
        :param separation_thresh: (Optional) Total sample% gap 1st & 2nd place keys must have for convergence
        """
        super().__init__(title, min_samples, dominance_thresh, separation_thresh)
        self._ordered: tuple[_B, ...] = tuple(sorted(buckets, key = lambda b: b.lower_bound))
        self._bounds: list[float] = [b.lower_bound for b in self._ordered]  # parallel list for bisect

    @abstractmethod
    def _value(self, movie: Movie) -> Optional[float]:
        """
        Classifies a movie into a number, enabling it to be
        placed into buckets of designated numerical ranges.

        :param movie: Movie to be processed
        :return: Number for the bucket to classify by, or None to discard sample
        """
        pass

    def _classify(self, value: float) -> Optional[_B]:  # selects a bucket for the key
        index: int = binary_search(self._bounds, value)
        if index <= 0: return None  # value is out of bounds of all buckets
        return self._ordered[index - 1]

    def _weights(self, movie: Movie) -> Optional[Mapping[_B, float]]:
        value: Optional[float] = self._value(movie)  # pick a value from the movie to gauge
        if value is None: return None  # discard sample
        bucket: Optional[_B] = self._classify(value)  # find the appropriate bucket
        if bucket is None: return None  # out of range
        return { bucket: 1.0 }
