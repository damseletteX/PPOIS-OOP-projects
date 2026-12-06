"""Custom class and generic key helper for testing sorting algorithms."""

import dataclasses
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


@dataclasses.dataclass(order=True)
class Asset:
    """Represents a financial asset: crypto/stocks/cash/deposit."""

    dollar_equivalent: float
    risk_lvl: int
    name: str

    def __str__(self) -> str:
        return (
            f"Asset(name={self.name!r}, value=${self.dollar_equivalent:.2f}, risk={self.risk_lvl})"
        )


def get_sort_key(item: T, key: Callable[[T], Any] | None = None) -> Any:
    """Extract sort key from item if key function is provided."""
    if key is not None:
        return key(item)
    return item
