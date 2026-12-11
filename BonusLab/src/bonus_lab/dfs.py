"""Minimal Graph and Depth-First Search (DFS) implementation."""


class Graph:
    """Adjacency-list graph supporting directed and undirected edges."""

    def __init__(self, directed: bool = False) -> None:
        """Initialize an empty graph."""
        self.directed = directed
        self.adjacency: dict[str, list[str]] = {}

    def add_vertex(self, vertex: str) -> None:
        """Add a vertex to the graph if not already present."""
        if not vertex:
            raise ValueError("Vertex name must not be empty.")
        if vertex not in self.adjacency:
            self.adjacency[vertex] = []

    def add_edge(self, source: str, target: str) -> None:
        """Add an edge from source to target (and reverse if undirected)."""
        self.add_vertex(source)
        self.add_vertex(target)
        if target not in self.adjacency[source]:
            self.adjacency[source].append(target)
        if not self.directed and source not in self.adjacency[target]:
            self.adjacency[target].append(source)

    def neighbors(self, vertex: str) -> list[str]:
        """Return a copy of adjacent vertices for the given vertex."""
        if vertex not in self.adjacency:
            raise ValueError(f"Unknown vertex: {vertex}")
        return list(self.adjacency[vertex])

    def vertices(self) -> list[str]:
        """Return all vertices in insertion order."""
        return list(self.adjacency.keys())


def depth_first_search(graph: Graph, start_vertex: str) -> list[str]:
    """Return vertices in iterative depth-first traversal order from start_vertex."""
    if start_vertex not in graph.adjacency:
        raise ValueError(f"Unknown start vertex: {start_vertex}")
    visited: set[str] = set()
    visit_order: list[str] = []
    stack: list[str] = [start_vertex]
    while stack:
        current_vertex = stack.pop()
        if current_vertex in visited:
            continue
        visited.add(current_vertex)
        visit_order.append(current_vertex)
        _push_unvisited_neighbors(graph, current_vertex, visited, stack)
    return visit_order


def _push_unvisited_neighbors(
    graph: Graph,
    current_vertex: str,
    visited: set[str],
    stack: list[str],
) -> None:
    """Push unvisited neighbors in reverse order so leftmost neighbor is popped first."""
    for neighbor in reversed(graph.neighbors(current_vertex)):
        if neighbor not in visited:
            stack.append(neighbor)


def find_path_dfs(graph: Graph, start_vertex: str, target_vertex: str) -> list[str] | None:
    """Find a path from start_vertex to target_vertex using DFS, or return None."""
    if start_vertex not in graph.adjacency:
        raise ValueError(f"Unknown start vertex: {start_vertex}")
    if target_vertex not in graph.adjacency:
        raise ValueError(f"Unknown target vertex: {target_vertex}")
    visited: set[str] = set()
    stack: list[tuple[str, list[str]]] = [(start_vertex, [start_vertex])]
    while stack:
        current_vertex, current_path = stack.pop()
        if current_vertex == target_vertex:
            return current_path
        if current_vertex in visited:
            continue
        visited.add(current_vertex)
        _push_unvisited_paths(graph, current_vertex, current_path, visited, stack)
    return None


def _push_unvisited_paths(
    graph: Graph,
    current_vertex: str,
    current_path: list[str],
    visited: set[str],
    stack: list[tuple[str, list[str]]],
) -> None:
    """Push candidate paths to unvisited neighbors onto the DFS stack."""
    for neighbor in reversed(graph.neighbors(current_vertex)):
        if neighbor not in visited:
            stack.append((neighbor, [*current_path, neighbor]))
