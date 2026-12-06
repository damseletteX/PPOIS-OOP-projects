"""Bidirectional (forward/reverse, mutable/const) iterators for UndirectedGraph."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, Self, TypeVar

from .exceptions import GraphIteratorError, ReadOnlyIteratorError
from .types import Edge, V

if TYPE_CHECKING:
    from .undirected_graph import UndirectedGraph

ItemT = TypeVar("ItemT")


class _BaseBidirectionalIterator(Generic[V, ItemT]):
    """Base bidirectional cursor iterator supporting next(), prev(), and optional removal."""

    _is_const: bool = True

    def __init__(self, graph: UndirectedGraph[V], reverse: bool = False) -> None:
        self._graph = graph
        self._reverse = reverse
        self._expected_version = graph._version
        self._items: list[ItemT] = []
        self._pos = 0
        self._last_returned: int | None = None
        self._refresh_items()

    def _build_forward_items(self) -> list[ItemT]:
        raise NotImplementedError

    def _refresh_items(self) -> None:
        items = self._build_forward_items()
        if self._reverse:
            items.reverse()
        self._items = items

    def _check_valid(self) -> None:
        if self._graph._version != self._expected_version:
            raise GraphIteratorError("Graph was modified externally; iterator is invalidated")

    def _remove_with(self, remover: Callable[[ItemT], None]) -> None:
        """Remove the last yielded element using `remover` and keep cursor aligned."""
        self._check_valid()
        if self._last_returned is None:
            raise GraphIteratorError("No current element to remove; call next() or prev() first")

        removed_idx = self._last_returned
        remover(self._items[removed_idx])

        if removed_idx < self._pos:
            self._pos -= 1
        self._last_returned = None
        self._expected_version = self._graph._version
        self._refresh_items()

    def is_reverse(self) -> bool:
        """Return True if this iterator traverses in reverse order."""
        return self._reverse

    def is_const(self) -> bool:
        """Return True if this iterator is read-only (const)."""
        return self._is_const

    def has_next(self) -> bool:
        """Return True if moving forward yields another element."""
        self._check_valid()
        return self._pos < len(self._items)

    def has_prev(self) -> bool:
        """Return True if moving backward yields another element."""
        self._check_valid()
        return self._pos > 0

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> ItemT:
        self._check_valid()
        if self._pos >= len(self._items):
            raise StopIteration
        item = self._items[self._pos]
        self._last_returned = self._pos
        self._pos += 1
        return item

    def next(self) -> ItemT:
        """Advance the iterator forward and return the element."""
        return self.__next__()

    def prev(self) -> ItemT:
        """Move the iterator backward and return the preceding element."""
        self._check_valid()
        if self._pos <= 0:
            raise StopIteration
        self._pos -= 1
        self._last_returned = self._pos
        return self._items[self._pos]

    def current(self) -> ItemT:
        """Return the element most recently yielded by next() or prev()."""
        self._check_valid()
        if self._last_returned is None:
            raise GraphIteratorError("Iterator has no current element; advance it first")
        return self._items[self._last_returned]

    def reset(self) -> None:
        """Reset cursor to the start of traversal."""
        self._check_valid()
        self._pos = 0
        self._last_returned = None


class ConstVertexIterator(_BaseBidirectionalIterator[V, V]):
    """Read-only bidirectional iterator over graph vertices."""

    _is_const = True

    def _build_forward_items(self) -> list[V]:
        return list(self._graph._vertices)

    def remove(self) -> None:
        """Disallow vertex removal through a const iterator."""
        raise ReadOnlyIteratorError("Cannot remove a vertex using a const vertex iterator")

    def __reversed__(self) -> ConstVertexIterator[V]:
        return ConstVertexIterator(self._graph, reverse=not self._reverse)


class VertexIterator(ConstVertexIterator[V]):
    """Mutable bidirectional iterator over graph vertices supporting remove()."""

    _is_const = False

    def remove(self) -> None:
        """Remove the last yielded vertex from the graph."""
        self._remove_with(self._graph.remove_vertex)

    def __reversed__(self) -> VertexIterator[V]:
        return VertexIterator(self._graph, reverse=not self._reverse)


class ConstEdgeIterator(_BaseBidirectionalIterator[V, Edge[V]]):
    """Read-only bidirectional iterator over all undirected edges as Edge(u, v) pairs."""

    _is_const = True

    def _build_forward_items(self) -> list[Edge[V]]:
        verts = self._graph._vertices
        matrix = self._graph._matrix
        count = len(verts)
        return [
            Edge(verts[i], verts[j])
            for i in range(count)
            for j in range(i + 1, count)
            if matrix[i][j]
        ]

    def remove(self) -> None:
        """Disallow edge removal through a const iterator."""
        raise ReadOnlyIteratorError("Cannot remove an edge using a const edge iterator")

    def __reversed__(self) -> ConstEdgeIterator[V]:
        return ConstEdgeIterator(self._graph, reverse=not self._reverse)


class EdgeIterator(ConstEdgeIterator[V]):
    """Mutable bidirectional iterator over all undirected edges supporting remove()."""

    _is_const = False

    def remove(self) -> None:
        """Remove the last yielded edge from the graph."""
        self._remove_with(lambda edge: self._graph.remove_edge(edge.first, edge.second))

    def __reversed__(self) -> EdgeIterator[V]:
        return EdgeIterator(self._graph, reverse=not self._reverse)


class _VertexScopedIterator(_BaseBidirectionalIterator[V, ItemT]):
    """Shared base for iterators scoped to a single anchor vertex."""

    def __init__(self, graph: UndirectedGraph[V], vertex: V, reverse: bool = False) -> None:
        self._vertex = vertex
        graph._require_vertex_index(vertex)
        super().__init__(graph, reverse=reverse)


class ConstIncidentEdgeIterator(_VertexScopedIterator[V, Edge[V]]):
    """Read-only bidirectional iterator over edges incident to a given vertex."""

    _is_const = True

    def _build_forward_items(self) -> list[Edge[V]]:
        idx = self._graph._require_vertex_index(self._vertex)
        verts = self._graph._vertices
        row = self._graph._matrix[idx]
        return [Edge(verts[idx], verts[j]) for j, connected in enumerate(row) if connected]

    def remove(self) -> None:
        """Disallow edge removal through a const incident-edge iterator."""
        raise ReadOnlyIteratorError("Cannot remove an edge using a const incident-edge iterator")

    def __reversed__(self) -> ConstIncidentEdgeIterator[V]:
        return ConstIncidentEdgeIterator(self._graph, self._vertex, reverse=not self._reverse)


class IncidentEdgeIterator(ConstIncidentEdgeIterator[V]):
    """Mutable bidirectional iterator over edges incident to a given vertex."""

    _is_const = False

    def remove(self) -> None:
        """Remove the last yielded incident edge from the graph."""
        self._remove_with(lambda edge: self._graph.remove_edge(edge.first, edge.second))

    def __reversed__(self) -> IncidentEdgeIterator[V]:
        return IncidentEdgeIterator(self._graph, self._vertex, reverse=not self._reverse)


class ConstAdjacentVertexIterator(_VertexScopedIterator[V, V]):
    """Read-only bidirectional iterator over vertices adjacent to a given vertex."""

    _is_const = True

    def _build_forward_items(self) -> list[V]:
        idx = self._graph._require_vertex_index(self._vertex)
        verts = self._graph._vertices
        row = self._graph._matrix[idx]
        return [verts[j] for j, connected in enumerate(row) if connected]

    def remove(self) -> None:
        """Disallow graph mutation through a const adjacent-vertex iterator."""
        raise ReadOnlyIteratorError("Cannot modify graph using a const adjacent-vertex iterator")

    def __reversed__(self) -> ConstAdjacentVertexIterator[V]:
        return ConstAdjacentVertexIterator(self._graph, self._vertex, reverse=not self._reverse)


class AdjacentVertexIterator(ConstAdjacentVertexIterator[V]):
    """Mutable bidirectional iterator over vertices adjacent to a given vertex."""

    _is_const = False

    def remove(self) -> None:
        """Remove the last yielded adjacent vertex (and its incident edges) from the graph."""
        self._remove_with(self._graph.remove_vertex)

    def __reversed__(self) -> AdjacentVertexIterator[V]:
        return AdjacentVertexIterator(self._graph, self._vertex, reverse=not self._reverse)


def ReverseVertexIterator(graph: UndirectedGraph[V]) -> VertexIterator[V]:
    """Create a reverse mutable vertex iterator."""
    return VertexIterator(graph, reverse=True)


def ConstReverseVertexIterator(graph: UndirectedGraph[V]) -> ConstVertexIterator[V]:
    """Create a reverse const vertex iterator."""
    return ConstVertexIterator(graph, reverse=True)


def ReverseEdgeIterator(graph: UndirectedGraph[V]) -> EdgeIterator[V]:
    """Create a reverse mutable edge iterator."""
    return EdgeIterator(graph, reverse=True)


def ConstReverseEdgeIterator(graph: UndirectedGraph[V]) -> ConstEdgeIterator[V]:
    """Create a reverse const edge iterator."""
    return ConstEdgeIterator(graph, reverse=True)


def ReverseIncidentEdgeIterator(graph: UndirectedGraph[V], vertex: V) -> IncidentEdgeIterator[V]:
    """Create a reverse mutable incident-edge iterator."""
    return IncidentEdgeIterator(graph, vertex, reverse=True)


def ConstReverseIncidentEdgeIterator(
    graph: UndirectedGraph[V], vertex: V
) -> ConstIncidentEdgeIterator[V]:
    """Create a reverse const incident-edge iterator."""
    return ConstIncidentEdgeIterator(graph, vertex, reverse=True)


def ReverseAdjacentVertexIterator(
    graph: UndirectedGraph[V], vertex: V
) -> AdjacentVertexIterator[V]:
    """Create a reverse mutable adjacent-vertex iterator."""
    return AdjacentVertexIterator(graph, vertex, reverse=True)


def ConstReverseAdjacentVertexIterator(
    graph: UndirectedGraph[V], vertex: V
) -> ConstAdjacentVertexIterator[V]:
    """Create a reverse const adjacent-vertex iterator."""
    return ConstAdjacentVertexIterator(graph, vertex, reverse=True)
