"""Generic bubble sort implementation for arrays, lists, and custom objects."""

from collections.abc import Callable, Iterable, MutableSequence
from typing import Any, TypeVar

from .sample_object import get_sort_key

T = TypeVar("T")


def _bubble_pass(
    arr: MutableSequence[T],
    limit: int,
    key: Callable[[T], Any] | None,
    descending: bool,
) -> bool:
    """Run one bubble-sort pass up to `limit` and return True if any swap occurred."""
    swapped = False
    for j in range(1, limit):
        left_key = get_sort_key(arr[j - 1], key)
        right_key = get_sort_key(arr[j], key)
        should_swap = (left_key < right_key) if descending else (left_key > right_key)
        if should_swap:
            arr[j - 1], arr[j] = arr[j], arr[j - 1]
            swapped = True
    return swapped


def bubble_sort(
    arr: MutableSequence[T],
    key: Callable[[T], Any] | None = None,
    descending: bool = False,
) -> None:
    """Sort a mutable sequence (e.g., list or array.array) in place using bubble sort."""
    if not isinstance(arr, MutableSequence):
        raise TypeError("bubble_sort requires a MutableSequence (e.g., list or array.array)")

    n = len(arr)
    for pass_num in range(n - 1):
        if not _bubble_pass(arr, n - pass_num, key, descending):
            break


def bubble_sorted(
    items: Iterable[T],
    key: Callable[[T], Any] | None = None,
    descending: bool = False,
) -> list[T]:
    """Return a new sorted list from any iterable using bubble sort."""
    result = list(items)
    bubble_sort(result, key=key, descending=descending)
    return result
