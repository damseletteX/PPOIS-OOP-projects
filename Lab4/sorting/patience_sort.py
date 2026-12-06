"""Generic patience sort implementation for arrays, lists, iterables, and custom objects."""

import bisect
import heapq
from collections.abc import Callable, Iterable, MutableSequence
from typing import Any, TypeVar

from .sample_object import get_sort_key

T = TypeVar("T")
HeapEntry = tuple[Any, int, int, T]


def deal_into_piles(
    items: Iterable[T],
    key: Callable[[T], Any] | None = None,
) -> list[list[T]]:
    """Deal items into patience-sort piles using binary search on pile tops."""
    piles: list[list[T]] = []
    pile_tops: list[Any] = []

    for item in items:
        item_key = get_sort_key(item, key)
        idx = bisect.bisect_left(pile_tops, item_key)
        if idx == len(piles):
            piles.append([item])
            pile_tops.append(item_key)
        else:
            piles[idx].append(item)
            pile_tops[idx] = item_key

    return piles


def _init_pile_heap(
    piles: list[list[T]],
    key: Callable[[T], Any] | None,
) -> tuple[list[HeapEntry[T]], int]:
    """Initialize a min-heap with the top element of each pile."""
    heap: list[HeapEntry[T]] = []
    tie_breaker = 0

    for pile_idx, pile in enumerate(piles):
        top_item = pile[-1]
        heapq.heappush(heap, (get_sort_key(top_item, key), pile_idx, tie_breaker, top_item))
        tie_breaker += 1

    return heap, tie_breaker


def _merge_piles(
    piles: list[list[T]],
    key: Callable[[T], Any] | None,
) -> list[T]:
    """Repeatedly pop the smallest pile top using a min-heap to build sorted order."""
    heap, tie_breaker = _init_pile_heap(piles, key)
    sorted_items: list[T] = []

    while heap:
        _, pile_idx, _, smallest_item = heapq.heappop(heap)
        sorted_items.append(smallest_item)
        piles[pile_idx].pop()

        if piles[pile_idx]:
            next_top = piles[pile_idx][-1]
            entry = (get_sort_key(next_top, key), pile_idx, tie_breaker, next_top)
            heapq.heappush(heap, entry)
            tie_breaker += 1

    return sorted_items


def patience_sort(
    items: Iterable[T],
    key: Callable[[T], Any] | None = None,
    descending: bool = False,
) -> list[T]:
    """Return a new sorted list from any iterable using patience sort."""
    piles = deal_into_piles(items, key=key)
    if not piles:
        return []

    sorted_items = _merge_piles(piles, key)
    if descending:
        sorted_items.reverse()
    return sorted_items


def patience_sort_inplace(
    arr: MutableSequence[T],
    key: Callable[[T], Any] | None = None,
    descending: bool = False,
) -> None:
    """Sort a mutable sequence (e.g., list or array.array) in place using patience sort."""
    if not isinstance(arr, MutableSequence):
        raise TypeError("patience_sort_inplace requires a MutableSequence")

    sorted_items = patience_sort(arr, key=key, descending=descending)
    for idx, value in enumerate(sorted_items):
        arr[idx] = value
