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
from typing import Any, Optional

import matplotlib.pyplot as plt

from cinephiles_tmdb_film.utils.constants import SEED

RANDOM: Random = Random(SEED)  # thread-safe, used for all random calls

def require_percentage(value: float) -> float:
    if not (0 <= value <= 1):
        raise ValueError(f"expected percentage is not of domain [0, 1]: {value}")
    return value

def swap(lst: list, index_a: int, index_b: int) -> None:
    """
    :param lst: List to have elements swapped
    :param index_a: Index to swap element from
    :param index_b: Index to swap element to
    """
    size: int = len(lst)
    if not (0 <= index_a < size): raise IndexError(f"Index out of range: {index_a}")
    if not (0 <= index_b < size): raise IndexError(f"Index out of range: {index_b}")
    element: Any = lst[index_a]
    lst[index_a] = lst[index_b]
    lst[index_b] = element

def percentage(value: float) -> float:
    """
    :param value: Value in numerical percentage form
    :return: Value in decimal form
    """
    return value / 100

def datestr_to_year(datestr: str) -> Optional[int]:
    """
    :param datestr: String to be parsed into a year
    :return: The year from the specified string, or None if not present
    """
    # Negative sign will cause chaos if allowed to be parsed as int
    if not datestr or len(datestr := datestr.strip()) < 4 or datestr.startswith("-"):
        return None
    try:
        return int(datestr[:4])
    except ValueError:  # string does not contain year as first section
        return None

def plot_weights(elements: Mapping[Any, int | float], title: str, top_n: int = 8) -> bool:
    if top_n <= 0 or not elements: return False

    ordered: list[tuple[Any, int | float]] = sorted(elements.items(), key = lambda kv: kv[1], reverse = True)
    if ordered[-1][1] < 0: raise ValueError(f"weights cannot be negative: {ordered[-1]}")

    total: float = sum(count for _, count in elements.items())
    if total <= 0: return False
    top: list[tuple[Any, int | float]] = ordered[:top_n]

    labels: list[str] = [str(key) for key, _ in top]
    weights: list[float] = [round(100 * float(count) / total, 1) for _, count in top]

    fig_size: tuple[float, float] = (10.0, max(4.0, len(labels) * 0.35))  # scale dynamically
    _, ax = plt.subplots(figsize = fig_size)
    ax.bar(labels[::-1], weights[::-1])  # reverse data
    ax.set_ylabel("Share (%)")
    ax.set_title(title)
    plt.tight_layout()
    plt.show()
    return True
