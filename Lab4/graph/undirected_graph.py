"""Generic undirected graph container implemented via an adjacency matrix."""

from __future__ import annotations

import copy as copy_mod
from collections.abc import Iterable
from typing import Any, Generic

from .algorithms import for_each
from .exceptions import (
    DuplicateEdgeError,
    DuplicateVertexError,
    EdgeNotFoundError,
    GraphIteratorError,
    SelfLoopError,
    VertexNotFoundError,
)
from .iterators import (
    AdjacentVertexIterator,
    ConstAdjacentVertexIterator,
    ConstEdgeIterator,
    ConstIncidentEdgeIterator,
    ConstVertexIterator,
    EdgeIterator,
    IncidentEdgeIterator,
    VertexIterator,
)
from .types import AdjacencyMatrix, Edge, V


class UndirectedGraph(Generic[V]):
    """Generic simple undirected graph backed by an encapsulated adjacency matrix."""

    # Public type aliases/descriptors customary in Python generic containers.
    ValueType = V
    EdgeType = Edge
    MatrixType = AdjacencyMatrix
    VertexIter = VertexIterator
    ConstVertexIter = ConstVertexIterator
    EdgeIter = EdgeIterator
    ConstEdgeIter = ConstEdgeIterator
    IncidentEdgeIter = IncidentEdgeIterator
    ConstIncidentEdgeIter = ConstIncidentEdgeIterator
    AdjacentVertexIter = AdjacentVertexIterator
    ConstAdjacentVertexIter = ConstAdjacentVertexIterator

    def __init__(
        self,
        vertices: Iterable[V] | None = None,
        edges: Iterable[tuple[V, V]] | None = None,
    ) -> None:
        """Create an empty undirected graph (or initialize with optional vertices/edges)."""
        self._vertices: list[V] = []
        self._matrix: AdjacencyMatrix = []
        self._edge_count: int = 0
        self._version: int = 0

        if vertices is not None:
            for vertex in vertices:
                self.add_vertex(vertex)
        if edges is not None:
            for u, v in edges:
                self.add_edge(u, v)

    @classmethod
    def from_graph(cls, other: UndirectedGraph[V]) -> UndirectedGraph[V]:
        """Copy-constructor factory creating a new graph with copied state from `other`."""
        return other.copy()

    def copy(self) -> UndirectedGraph[V]:
        """Return an independent copy of this graph's structure and vertex references."""
        cloned: UndirectedGraph[V] = UndirectedGraph()
        cloned._vertices = list(self._vertices)
        cloned._matrix = [row[:] for row in self._matrix]
        cloned._edge_count = self._edge_count
        return cloned

    def clone(self) -> UndirectedGraph[V]:
        """Alias for copy()."""
        return self.copy()

    def __copy__(self) -> UndirectedGraph[V]:
        return self.copy()

    def __deepcopy__(self, memo: dict[int, Any]) -> UndirectedGraph[V]:
        cloned: UndirectedGraph[V] = UndirectedGraph()
        cloned._vertices = copy_mod.deepcopy(self._vertices, memo)
        cloned._matrix = [row[:] for row in self._matrix]
        cloned._edge_count = self._edge_count
        return cloned

    def assign_from(self, other: UndirectedGraph[V]) -> UndirectedGraph[V]:
        """Replace this graph's state with a copy of `other`'s state (copy-assignment)."""
        if not isinstance(other, UndirectedGraph):
            raise TypeError("assign_from requires an UndirectedGraph instance")
        if other is self:
            return self
        self._vertices = list(other._vertices)
        self._matrix = [row[:] for row in other._matrix]
        self._edge_count = other._edge_count
        self._version += 1
        return self

    def __del__(self) -> None:
        """Release internal storage references when the container is garbage collected."""
        if hasattr(self, "_vertices"):
            self._vertices.clear()
        if hasattr(self, "_matrix"):
            self._matrix.clear()

    def _find_vertex_index(self, vertex: V) -> int | None:
        for idx, existing in enumerate(self._vertices):
            if existing == vertex:
                return idx
        return None

    def _require_vertex_index(self, vertex: V) -> int:
        idx = self._find_vertex_index(vertex)
        if idx is None:
            raise VertexNotFoundError(f"Vertex {vertex!r} not found in graph")
        return idx

    def is_empty(self) -> bool:
        """Return True if the graph contains no vertices."""
        return len(self._vertices) == 0

    def empty(self) -> bool:
        """Alias for is_empty()."""
        return self.is_empty()

    def __bool__(self) -> bool:
        return not self.is_empty()

    def clear(self) -> None:
        """Remove all vertices and edges from the graph."""
        self._vertices.clear()
        self._matrix.clear()
        self._edge_count = 0
        self._version += 1

    def vertex_count(self) -> int:
        """Return the number of vertices in the graph."""
        return len(self._vertices)

    def __len__(self) -> int:
        return self.vertex_count()

    def edge_count(self) -> int:
        """Return the number of undirected edges in the graph."""
        return self._edge_count

    def has_vertex(self, vertex: V) -> bool:
        """Return True if `vertex` is present in the graph."""
        return self._find_vertex_index(vertex) is not None

    def __contains__(self, vertex: object) -> bool:
        return self._find_vertex_index(vertex) is not None  # type: ignore[arg-type]

    def has_edge(self, u: V, v: V) -> bool:
        """Return True if an undirected edge exists between `u` and `v`."""
        idx_u = self._find_vertex_index(u)
        idx_v = self._find_vertex_index(v)
        if idx_u is None or idx_v is None:
            return False
        return self._matrix[idx_u][idx_v]

    def vertex_degree(self, vertex: V) -> int:
        """Return the degree (number of incident edges) of `vertex`."""
        idx = self._require_vertex_index(vertex)
        return sum(1 for connected in self._matrix[idx] if connected)

    def edge_degree(self, u: V, v: V) -> int:
        """Return the degree of edge (u, v): number of other edges adjacent to it."""
        idx_u = self._require_vertex_index(u)
        idx_v = self._require_vertex_index(v)
        if not self._matrix[idx_u][idx_v]:
            raise EdgeNotFoundError(f"Edge ({u!r}, {v!r}) does not exist in graph")
        deg_u = sum(1 for connected in self._matrix[idx_u] if connected)
        deg_v = sum(1 for connected in self._matrix[idx_v] if connected)
        return deg_u + deg_v - 2

    def add_vertex(self, vertex: V) -> None:
        """Add a new vertex to the graph, expanding the adjacency matrix."""
        if self._find_vertex_index(vertex) is not None:
            raise DuplicateVertexError(f"Vertex {vertex!r} already exists in graph")

        for row in self._matrix:
            row.append(False)
        self._vertices.append(vertex)
        self._matrix.append([False] * len(self._vertices))
        self._version += 1

    def add_edge(self, u: V, v: V) -> None:
        """Add an undirected edge between existing vertices `u` and `v`."""
        idx_u = self._require_vertex_index(u)
        idx_v = self._require_vertex_index(v)
        if idx_u == idx_v:
            raise SelfLoopError(f"Self-loop on vertex {u!r} is not allowed")
        if self._matrix[idx_u][idx_v]:
            raise DuplicateEdgeError(f"Edge ({u!r}, {v!r}) already exists in graph")

        self._matrix[idx_u][idx_v] = True
        self._matrix[idx_v][idx_u] = True
        self._edge_count += 1
        self._version += 1

    def remove_vertex(self, vertex: V) -> None:
        """Remove `vertex` and all its incident edges from the graph."""
        idx = self._require_vertex_index(vertex)
        incident_count = sum(1 for connected in self._matrix[idx] if connected)

        del self._vertices[idx]
        del self._matrix[idx]
        for row in self._matrix:
            del row[idx]

        self._edge_count -= incident_count
        self._version += 1

    def remove_edge(self, u: V, v: V) -> None:
        """Remove the undirected edge between `u` and `v`."""
        idx_u = self._require_vertex_index(u)
        idx_v = self._require_vertex_index(v)
        if not self._matrix[idx_u][idx_v]:
            raise EdgeNotFoundError(f"Edge ({u!r}, {v!r}) does not exist in graph")

        self._matrix[idx_u][idx_v] = False
        self._matrix[idx_v][idx_u] = False
        self._edge_count -= 1
        self._version += 1

    def remove_vertex_at(self, iterator: ConstVertexIterator[V]) -> None:
        """Remove the vertex currently pointed to by `iterator`."""
        if not isinstance(iterator, ConstVertexIterator):
            raise TypeError("remove_vertex_at requires a vertex iterator")
        if iterator._graph is not self:
            raise GraphIteratorError("Iterator does not belong to this graph")
        iterator.remove()

    def remove_edge_at(self, iterator: ConstEdgeIterator[V] | ConstIncidentEdgeIterator[V]) -> None:
        """Remove the edge currently pointed to by `iterator`."""
        if not isinstance(iterator, (ConstEdgeIterator, ConstIncidentEdgeIterator)):
            raise TypeError("remove_edge_at requires an edge or incident-edge iterator")
        if iterator._graph is not self:
            raise GraphIteratorError("Iterator does not belong to this graph")
        iterator.remove()

    # --- Iterator factories ---

    def vertices(self) -> VertexIterator[V]:
        """Return a mutable forward bidirectional iterator over vertices."""
        return VertexIterator(self, reverse=False)

    def rvertices(self) -> VertexIterator[V]:
        """Return a mutable reverse bidirectional iterator over vertices."""
        return VertexIterator(self, reverse=True)

    def cvertices(self) -> ConstVertexIterator[V]:
        """Return a const (read-only) forward bidirectional iterator over vertices."""
        return ConstVertexIterator(self, reverse=False)

    def crvertices(self) -> ConstVertexIterator[V]:
        """Return a const (read-only) reverse bidirectional iterator over vertices."""
        return ConstVertexIterator(self, reverse=True)

    def edges(self) -> EdgeIterator[V]:
        """Return a mutable forward bidirectional iterator over edges."""
        return EdgeIterator(self, reverse=False)

    def redges(self) -> EdgeIterator[V]:
        """Return a mutable reverse bidirectional iterator over edges."""
        return EdgeIterator(self, reverse=True)

    def cedges(self) -> ConstEdgeIterator[V]:
        """Return a const (read-only) forward bidirectional iterator over edges."""
        return ConstEdgeIterator(self, reverse=False)

    def credges(self) -> ConstEdgeIterator[V]:
        """Return a const (read-only) reverse bidirectional iterator over edges."""
        return ConstEdgeIterator(self, reverse=True)

    def incident_edges(self, vertex: V) -> IncidentEdgeIterator[V]:
        """Return a mutable forward bidirectional iterator over edges incident to `vertex`."""
        return IncidentEdgeIterator(self, vertex, reverse=False)

    def rincident_edges(self, vertex: V) -> IncidentEdgeIterator[V]:
        """Return a mutable reverse bidirectional iterator over edges incident to `vertex`."""
        return IncidentEdgeIterator(self, vertex, reverse=True)

    def cincident_edges(self, vertex: V) -> ConstIncidentEdgeIterator[V]:
        """Return a const forward bidirectional iterator over edges incident to `vertex`."""
        return ConstIncidentEdgeIterator(self, vertex, reverse=False)

    def crincident_edges(self, vertex: V) -> ConstIncidentEdgeIterator[V]:
        """Return a const reverse bidirectional iterator over edges incident to `vertex`."""
        return ConstIncidentEdgeIterator(self, vertex, reverse=True)

    def adjacent_vertices(self, vertex: V) -> AdjacentVertexIterator[V]:
        """Return a mutable forward bidirectional iterator over vertices adjacent to `vertex`."""
        return AdjacentVertexIterator(self, vertex, reverse=False)

    def radjacent_vertices(self, vertex: V) -> AdjacentVertexIterator[V]:
        """Return a mutable reverse bidirectional iterator over vertices adjacent to `vertex`."""
        return AdjacentVertexIterator(self, vertex, reverse=True)

    def cadjacent_vertices(self, vertex: V) -> ConstAdjacentVertexIterator[V]:
        """Return a const forward bidirectional iterator over vertices adjacent to `vertex`."""
        return ConstAdjacentVertexIterator(self, vertex, reverse=False)

    def cradjacent_vertices(self, vertex: V) -> ConstAdjacentVertexIterator[V]:
        """Return a const reverse bidirectional iterator over vertices adjacent to `vertex`."""
        return ConstAdjacentVertexIterator(self, vertex, reverse=True)

    def __iter__(self) -> ConstVertexIterator[V]:
        return self.cvertices()

    def __reversed__(self) -> ConstVertexIterator[V]:
        return self.crvertices()

    # --- Comparison operators ---

    def _map_vertices_to(self, other: UndirectedGraph[V]) -> list[int] | None:
        index_map: list[int] = []
        for vertex in self._vertices:
            other_idx = other._find_vertex_index(vertex)
            if other_idx is None:
                return None
            index_map.append(other_idx)
        return index_map

    def _edges_match(self, other: UndirectedGraph[V], index_map: list[int]) -> bool:
        count = len(self._vertices)
        for i in range(count):
            for j in range(i + 1, count):
                if self._matrix[i][j] != other._matrix[index_map[i]][index_map[j]]:
                    return False
        return True

    def _canonical_edges(self, old_to_sorted: dict[int, int]) -> list[tuple[int, int]]:
        count = len(self._vertices)
        edges: list[tuple[int, int]] = []
        for i in range(count):
            for j in range(i + 1, count):
                if self._matrix[i][j]:
                    a, b = old_to_sorted[i], old_to_sorted[j]
                    edges.append((a, b) if a < b else (b, a))
        edges.sort()
        return edges

    def _canonical_signature(self) -> tuple[int, int, list[Any], list[tuple[int, int]]]:
        """Build order-independent canonical key for total ordering when V is orderable."""
        indexed = sorted(
            enumerate(self._vertices),
            key=lambda pair: pair[1],  # type: ignore[arg-type, return-value]
        )
        sorted_verts = [vertex for _, vertex in indexed]
        old_to_sorted = {old_idx: new_idx for new_idx, (old_idx, _) in enumerate(indexed)}
        return (
            len(self._vertices),
            self._edge_count,
            sorted_verts,
            self._canonical_edges(old_to_sorted),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, UndirectedGraph):
            return NotImplemented
        if len(self._vertices) != len(other._vertices) or self._edge_count != other._edge_count:
            return False
        index_map = self._map_vertices_to(other)
        if index_map is None:
            return False
        return self._edges_match(other, index_map)

    def __ne__(self, other: object) -> bool:
        eq = self.__eq__(other)
        if eq is NotImplemented:
            return NotImplemented
        return not eq

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, UndirectedGraph):
            return NotImplemented
        if len(self._vertices) != len(other._vertices):
            return len(self._vertices) < len(other._vertices)
        if self._edge_count != other._edge_count:
            return self._edge_count < other._edge_count
        return self._canonical_signature() < other._canonical_signature()

    def __le__(self, other: object) -> bool:
        if not isinstance(other, UndirectedGraph):
            return NotImplemented
        return self.__eq__(other) or self.__lt__(other)

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, UndirectedGraph):
            return NotImplemented
        return other.__lt__(self)

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, UndirectedGraph):
            return NotImplemented
        return other.__le__(self)

    # --- Textual representation via iterators and generic traversal ---

    def _format_vertex_line(self, vertex: V) -> str:
        neighbors: list[str] = []
        for_each(self.cadjacent_vertices(vertex), lambda adj: neighbors.append(repr(adj)))
        return f"  {vertex!r}: [{', '.join(neighbors)}]"

    def __str__(self) -> str:
        """Render the graph using its const iterators and the generic for_each algorithm."""
        if self.is_empty():
            return "UndirectedGraph(empty)"

        lines = [f"UndirectedGraph(vertices={self.vertex_count()}, edges={self.edge_count()}):"]
        for_each(self.cvertices(), lambda v: lines.append(self._format_vertex_line(v)))
        return "\n".join(lines)

    def __repr__(self) -> str:
        verts: list[V] = []
        edges_list: list[tuple[V, V]] = []
        for_each(self.cvertices(), verts.append)
        for_each(self.cedges(), lambda e: edges_list.append((e.first, e.second)))
        return f"UndirectedGraph(vertices={verts!r}, edges={edges_list!r})"
