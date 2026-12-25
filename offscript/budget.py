"""Keeps spending under a limit. Prices are rupees before GST."""

import threading
from contextlib import contextmanager

STT_PER_MINUTE = 0.49
PRISM_PER_MILLION = 4.0
TRANSLATE_PER_1000 = 2.0
LLM_IN_PER_MILLION = 10.0
LLM_OUT_PER_MILLION = 25.0


class OutOfBudget(Exception):
    pass


class Budget:
    """`already` is what earlier sessions of the same run spent. `book` is told about every purchase."""

    def __init__(self, limit, already=0.0, book=None):
        self.limit = float(limit)
        self.spent = already
        self.by_kind = {"earlier": already} if already else {}
        self._book = book
        self._held = 0.0
        self._lock = threading.Lock()

    @contextmanager
    def buying(self, kind, most):
        """Sets money aside before a request, so requests running side by side cannot pass the limit."""
        with self._lock:
            if not self.spent + self._held + most <= self.limit:
                raise OutOfBudget(f"Limit of Rs {self.limit:.2f} reached (spent about Rs {self.spent:.2f})")
            self._held += most
        bill = []
        try:
            yield bill.append
        finally:
            with self._lock:
                self._held -= most
                self.spent += sum(bill)
                self.by_kind[kind] = self.by_kind.get(kind, 0.0) + sum(bill)
                if self._book and sum(bill):
                    self._book(kind, sum(bill))


def speech_cost(chars, price_per_1000):
    return chars * price_per_1000 / 1000


def clip_cost(chars, price_per_1000):
    """One clip: speak it, write it down, judge it. Assumes 14 characters a second."""
    return speech_cost(chars, price_per_1000) + chars / 14 / 60 * STT_PER_MINUTE + 400 * PRISM_PER_MILLION / 1e6
