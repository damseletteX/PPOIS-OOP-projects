"""Generic algorithms operating on graph iterators and function objects."""

from collections.abc import Callable, Iterable
from typing import Any, TypeVar

T = TypeVar("T")


def for_each(iterable: Iterable[T], func: Callable[[T], Any]) -> None:
    """Apply `func` to each element yielded by `iterable` (std::for_each analogue)."""
    for item in iterable:
        func(item)


def find_if(iterable: Iterable[T], predicate: Callable[[T], bool]) -> T | None:
    """Return the first element satisfying `predicate`, or None if not found."""
    for item in iterable:
        if predicate(item):
            return item
    return None


def count_if(iterable: Iterable[T], predicate: Callable[[T], bool]) -> int:
    """Count elements in `iterable` satisfying `predicate`."""
    total = 0
    for item in iterable:
        if predicate(item):
            total += 1
    return total


def collect(iterable: Iterable[T]) -> list[T]:
    """Materialize all elements from an iterator/iterable into a list."""
    return list(iterable)
