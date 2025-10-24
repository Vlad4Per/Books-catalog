import re
from collections import Counter
from typing import Callable, TypeVar, Iterable

T = TypeVar("T")


def get_first_matching_object(predicate: Callable[[T], bool], objects: Iterable[T]) -> T | None:
    """
    Returns the first object matching the given predicate.

    Args:
        predicate: Function that returns True for matching objects.
        objects: Iterable of objects to search.

    Returns:
        The first matching object or None if no match is found.
    """
    for obj in objects:
        if predicate(obj):
            return obj
    return None


def word_statistics(lines: list[str]) -> dict[str, int]:
    """
    Returns word frequency (case is ignored) statistics from a list of text lines
    sorted by frequency and alphabetically.

    Args:
        lines: List of text lines (maximum of 80,000).

    Returns:
        A dictionary mapping each word to its frequency.
    """
    stats = Counter()
    lines = lines[:80_000]
    for line in lines:
        words = re.findall('[a-zа-яё]+', line, flags=re.IGNORECASE)
        stats.update(w.lower() for w in words)
    sorted_items = sorted(stats.items(), key=lambda x: (-x[1], x[0]))
    return dict(sorted_items)
