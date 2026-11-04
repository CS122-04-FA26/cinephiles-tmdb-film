"""
Project: cinephiles-tmdb-film
File: throttle.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-03
"""

from __future__ import annotations

from typing import List, Deque
from collections import namedtuple, deque
from time import time as now, sleep


class Throttle:
    _Rule = namedtuple("_Rule", ["limit", "window", "ticks"])
    _constructor_access = object()  # prevents unauthorized instantiation

    def __init__(self, rules: List[Throttle._Rule], key: object):
        if key != Throttle._constructor_access:  # throttles must be built from builder
            raise ValueError("class cannot be instantiated directly")
        self.__rules = rules

    @staticmethod
    def _clean_ticks(rule: _Rule, ts: float) -> None:
        # get rid of ticks which have left our horizon window
        horizon: float = ts - rule.window
        ticks: Deque[float] = rule.ticks
        while ticks and ticks[0] < horizon:
            ticks.popleft()

    def tick(self) -> None:
        """
        Ticks the throttle, sleeping for any violated rules

        Each tick represents an action that should be throttled.
        Sleep duration will only last for the minimum amount of
        time for all throttle conditions to be satisfied.
        """
        ts: float = now()
        for rule in self.__rules:
            self._clean_ticks(rule, ts)
            if len(rule.ticks) >= rule.limit:
                dropped: float = rule.ticks.popleft()
                delay: float = rule.window - (ts - dropped)
                sleep(delay)
                ts = now()  # timestamp should be updated, since we've slept
        for rule in self.__rules:
            rule.ticks.append(ts)


    class Builder:
        def __init__(self):
            self.__throttles: List[Throttle._Rule] = list()

        def add(self, limit: int, window: float) -> Throttle.Builder:
            """
            :param limit: Number of times the throttle can be ticked within the time window
            :param window: Time span, in seconds, in which the tick limit is constrained to
            :return: builder reference
            """
            if limit <= 0: raise ValueError(f"throttle rule limit must be positive: {limit}")
            if window <= 0: raise ValueError(f"throttle rule window must be positive: {window}")
            self.__throttles.append(Throttle._Rule(limit, window, deque()))
            return self

        def build(self) -> Throttle:
            s: List[Throttle._Rule] = sorted(self.__throttles, key=lambda r: r.limit / r.window)
            return Throttle(s, Throttle._constructor_access)
