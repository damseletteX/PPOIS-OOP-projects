"""Generic type aliases and Edge pair descriptor for the graph module."""

from typing import Generic, NamedTuple, TypeAlias, TypeVar

V = TypeVar("V")

AdjacencyMatrix: TypeAlias = list[list[bool]]


class Edge(Generic[V], NamedTuple):
    """Immutable ordered pair representing an edge between two vertices (std::pair analogue)."""

    first: V
    second: V
