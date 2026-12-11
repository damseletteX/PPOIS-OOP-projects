"""Unit tests for Graph and Depth-First Search functions."""

import pytest

from bonus_lab.dfs import Graph, depth_first_search, find_path_dfs


def test_graph_add_vertex_and_edge_validation() -> None:
    """Adding empty vertices or querying unknown vertices raises ValueError."""
    graph = Graph()
    with pytest.raises(ValueError, match="empty"):
        graph.add_vertex("")
    with pytest.raises(ValueError, match="Unknown vertex"):
        graph.neighbors("missing")


def test_undirected_graph_deduplicates_edges() -> None:
    """Undirected graph stores symmetric neighbors without duplicates."""
    graph = Graph()
    graph.add_edge("A", "B")
    graph.add_edge("A", "B")
    assert graph.vertices() == ["A", "B"]
    assert graph.neighbors("A") == ["B"]
    assert graph.neighbors("B") == ["A"]


def test_directed_graph_neighbors() -> None:
    """Directed graph adds only the forward edge."""
    graph = Graph(directed=True)
    graph.add_edge("A", "B")
    assert graph.neighbors("A") == ["B"]
    assert graph.neighbors("B") == []


def test_depth_first_search_order_with_cycle() -> None:
    """DFS explores leftmost branch deeply and handles cycles without looping."""
    graph = Graph()
    graph.add_edge("1", "2")
    graph.add_edge("1", "3")
    graph.add_edge("2", "4")
    graph.add_edge("2", "5")
    graph.add_edge("4", "1")
    assert depth_first_search(graph, "1") == ["1", "2", "4", "5", "3"]


def test_depth_first_search_ignores_disconnected_components() -> None:
    """DFS only visits vertices reachable from start_vertex."""
    graph = Graph()
    graph.add_edge("A", "B")
    graph.add_edge("C", "D")
    assert depth_first_search(graph, "A") == ["A", "B"]


def test_depth_first_search_unknown_start_raises() -> None:
    """DFS raises ValueError when start_vertex does not exist."""
    graph = Graph()
    with pytest.raises(ValueError, match="Unknown start vertex"):
        depth_first_search(graph, "Z")


def test_find_path_dfs_found_and_missing() -> None:
    """find_path_dfs returns a valid path when reachable and None otherwise."""
    graph = Graph(directed=True)
    graph.add_edge("start", "mid")
    graph.add_edge("mid", "goal")
    graph.add_edge("start", "dead")
    graph.add_vertex("isolated")

    assert find_path_dfs(graph, "start", "start") == ["start"]
    assert find_path_dfs(graph, "start", "goal") == ["start", "mid", "goal"]
    assert find_path_dfs(graph, "start", "isolated") is None


def test_find_path_dfs_handles_cycles_and_unknown_vertices() -> None:
    """find_path_dfs terminates on cyclic graphs and validates vertex names."""
    graph = Graph(directed=True)
    graph.add_edge("A", "B")
    graph.add_edge("B", "A")
    graph.add_vertex("C")

    assert find_path_dfs(graph, "A", "C") is None
    with pytest.raises(ValueError, match="Unknown start vertex"):
        find_path_dfs(graph, "missing", "A")
    with pytest.raises(ValueError, match="Unknown target vertex"):
        find_path_dfs(graph, "A", "missing")
