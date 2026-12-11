"""Unit tests for Task 2: generic UndirectedGraph (adjacency matrix) and iterators."""

import copy

import pytest

from graph import (
    ConstReverseAdjacentVertexIterator,
    ConstReverseEdgeIterator,
    ConstReverseIncidentEdgeIterator,
    ConstReverseVertexIterator,
    DuplicateEdgeError,
    DuplicateVertexError,
    Edge,
    EdgeNotFoundError,
    GraphIteratorError,
    ReadOnlyIteratorError,
    ReverseAdjacentVertexIterator,
    ReverseEdgeIterator,
    ReverseIncidentEdgeIterator,
    ReverseVertexIterator,
    SelfLoopError,
    UndirectedGraph,
    VertexNotFoundError,
    collect,
    count_if,
    find_if,
    for_each,
)
from sorting import Asset


def make_sample_graph() -> UndirectedGraph[str]:
    return UndirectedGraph(
        vertices=["A", "B", "C", "D"],
        edges=[("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")],
    )


def test_empty_and_lifecycle():
    g: UndirectedGraph[int] = UndirectedGraph()
    assert g.is_empty()
    assert g.empty()
    assert not bool(g)
    assert g.vertex_count() == 0
    assert len(g) == 0
    assert g.edge_count() == 0
    assert str(g) == "UndirectedGraph(empty)"

    g.add_vertex(1)
    assert not g.is_empty()
    assert bool(g)
    g.clear()
    assert g.is_empty()
    assert g.edge_count() == 0

    g.__del__()
    assert g.is_empty()


def test_copy_clone_assign_and_deepcopy():
    g1 = make_sample_graph()
    g2 = g1.copy()
    g3 = g1.clone()
    g4 = UndirectedGraph.from_graph(g1)
    g5 = copy.copy(g1)
    g6 = copy.deepcopy(g1)

    for g in (g2, g3, g4, g5, g6):
        assert g == g1
        assert g is not g1

    # Mutating copy does not affect original.
    g2.remove_edge("A", "B")
    g2.add_vertex("E")
    assert g1.has_edge("A", "B")
    assert not g1.has_vertex("E")

    # assign_from and self-assignment
    target: UndirectedGraph[str] = UndirectedGraph(vertices=["Z"])
    assert target.assign_from(g1) is target
    assert target == g1
    assert target.assign_from(target) is target

    with pytest.raises(TypeError):
        target.assign_from("not a graph")  # type: ignore[arg-type]


def test_vertex_and_edge_operations_and_degrees():
    g = make_sample_graph()
    assert g.vertex_count() == 4
    assert g.edge_count() == 4
    assert g.has_vertex("C")
    assert "C" in g
    assert "Z" not in g
    assert g.has_edge("A", "B")
    assert g.has_edge("B", "A")
    assert not g.has_edge("A", "D")
    assert not g.has_edge("A", "Z")

    assert g.vertex_degree("A") == 2
    assert g.vertex_degree("C") == 3
    assert g.vertex_degree("D") == 1
    # Edge (A, C) has adjacent edges (A, B), (B, C), (C, D) -> deg(A)+deg(C)-2 = 3
    assert g.edge_degree("A", "C") == 3
    assert g.edge_degree("C", "D") == 2

    g.remove_edge("B", "C")
    assert not g.has_edge("B", "C")
    assert g.edge_count() == 3
    assert g.vertex_degree("C") == 2

    g.remove_vertex("C")
    assert not g.has_vertex("C")
    assert g.vertex_count() == 3
    assert g.edge_count() == 1
    assert g.has_edge("A", "B")


def test_error_conditions():
    g = make_sample_graph()

    with pytest.raises(DuplicateVertexError):
        g.add_vertex("A")
    with pytest.raises(VertexNotFoundError):
        g.remove_vertex("Z")
    with pytest.raises(VertexNotFoundError):
        g.vertex_degree("Z")
    with pytest.raises(VertexNotFoundError):
        g.add_edge("A", "Z")
    with pytest.raises(SelfLoopError):
        g.add_edge("A", "A")
    with pytest.raises(DuplicateEdgeError):
        g.add_edge("A", "B")
    with pytest.raises(EdgeNotFoundError):
        g.remove_edge("A", "D")
    with pytest.raises(EdgeNotFoundError):
        g.edge_degree("A", "D")
    with pytest.raises(VertexNotFoundError):
        g.incident_edges("Z")
    with pytest.raises(VertexNotFoundError):
        g.adjacent_vertices("Z")


def test_comparisons():
    g1 = UndirectedGraph(["A", "B", "C"], [("A", "B"), ("B", "C")])
    g2 = UndirectedGraph(["C", "A", "B"], [("C", "B"), ("B", "A")])
    assert g1 == g2
    assert not (g1 != g2)
    assert g1 <= g2
    assert g1 >= g2
    assert not (g1 < g2)
    assert not (g1 > g2)

    g_smaller_verts = UndirectedGraph(["A", "B"], [("A", "B")])
    assert g_smaller_verts < g1
    assert g1 > g_smaller_verts
    assert g_smaller_verts <= g1
    assert g1 >= g_smaller_verts
    assert g_smaller_verts != g1

    g_fewer_edges = UndirectedGraph(["A", "B", "C"], [("A", "B")])
    assert g_fewer_edges < g1

    g_diff_label = UndirectedGraph(["A", "B", "D"], [("A", "B"), ("B", "D")])
    assert g1 < g_diff_label

    g_same_verts_diff_edge = UndirectedGraph(["A", "B", "C"], [("A", "B"), ("A", "C")])
    assert g_same_verts_diff_edge < g1

    assert (g1 == "not a graph") is False
    assert (g1 != "not a graph") is True
    assert g1.__lt__("not a graph") is NotImplemented
    assert g1.__le__("not a graph") is NotImplemented
    assert g1.__gt__("not a graph") is NotImplemented
    assert g1.__ge__("not a graph") is NotImplemented


def test_all_iterators_forward_reverse_const_and_bidirectional():
    g = make_sample_graph()

    # Vertex iterators
    assert list(g.vertices()) == ["A", "B", "C", "D"]
    assert list(g.rvertices()) == ["D", "C", "B", "A"]
    assert list(g.cvertices()) == ["A", "B", "C", "D"]
    assert list(g.crvertices()) == ["D", "C", "B", "A"]
    assert list(iter(g)) == ["A", "B", "C", "D"]
    assert list(reversed(g)) == ["D", "C", "B", "A"]
    assert list(reversed(g.cvertices())) == ["D", "C", "B", "A"]
    assert list(reversed(g.vertices())) == ["D", "C", "B", "A"]
    assert list(ReverseVertexIterator(g)) == ["D", "C", "B", "A"]
    assert list(ConstReverseVertexIterator(g)) == ["D", "C", "B", "A"]

    # Edge iterators
    expected_edges = [Edge("A", "B"), Edge("A", "C"), Edge("B", "C"), Edge("C", "D")]
    assert list(g.edges()) == expected_edges
    assert list(g.redges()) == list(reversed(expected_edges))
    assert list(g.cedges()) == expected_edges
    assert list(g.credges()) == list(reversed(expected_edges))
    assert list(reversed(g.edges())) == list(reversed(expected_edges))
    assert list(reversed(g.cedges())) == list(reversed(expected_edges))
    assert list(ReverseEdgeIterator(g)) == list(reversed(expected_edges))
    assert list(ConstReverseEdgeIterator(g)) == list(reversed(expected_edges))

    # Incident edge iterators
    expected_inc = [Edge("C", "A"), Edge("C", "B"), Edge("C", "D")]
    assert list(g.incident_edges("C")) == expected_inc
    assert list(g.rincident_edges("C")) == list(reversed(expected_inc))
    assert list(g.cincident_edges("C")) == expected_inc
    assert list(g.crincident_edges("C")) == list(reversed(expected_inc))
    assert list(reversed(g.incident_edges("C"))) == list(reversed(expected_inc))
    assert list(reversed(g.cincident_edges("C"))) == list(reversed(expected_inc))
    assert list(ReverseIncidentEdgeIterator(g, "C")) == list(reversed(expected_inc))
    assert list(ConstReverseIncidentEdgeIterator(g, "C")) == list(reversed(expected_inc))

    # Adjacent vertex iterators
    expected_adj = ["A", "B", "D"]
    assert list(g.adjacent_vertices("C")) == expected_adj
    assert list(g.radjacent_vertices("C")) == list(reversed(expected_adj))
    assert list(g.cadjacent_vertices("C")) == expected_adj
    assert list(g.cradjacent_vertices("C")) == list(reversed(expected_adj))
    assert list(reversed(g.adjacent_vertices("C"))) == list(reversed(expected_adj))
    assert list(reversed(g.cadjacent_vertices("C"))) == list(reversed(expected_adj))
    assert list(ReverseAdjacentVertexIterator(g, "C")) == list(reversed(expected_adj))
    assert list(ConstReverseAdjacentVertexIterator(g, "C")) == list(reversed(expected_adj))

    # Bidirectional stepping with next(), prev(), current(), reset()
    vit = g.vertices()
    assert not vit.is_const()
    assert not vit.is_reverse()
    assert not vit.has_prev()
    with pytest.raises(GraphIteratorError):
        vit.current()
    with pytest.raises(StopIteration):
        vit.prev()

    assert vit.next() == "A"
    assert vit.current() == "A"
    assert vit.next() == "B"
    assert vit.has_prev()
    assert vit.prev() == "B"
    assert vit.current() == "B"
    assert vit.prev() == "A"
    assert not vit.has_prev()
    vit.reset()
    assert vit.next() == "A"


def test_remove_via_iterators_and_const_protection():
    # Remove vertex while iterating forward
    g1 = make_sample_graph()
    vit = g1.vertices()
    seen = []
    while vit.has_next():
        v = next(vit)
        if v == "B":
            vit.remove()
        else:
            seen.append(v)
    assert seen == ["A", "C", "D"]
    assert list(g1.cvertices()) == ["A", "C", "D"]

    # Remove vertex via reverse iterator after stepping backward with prev()
    g2 = make_sample_graph()
    rvit = g2.rvertices()
    assert rvit.is_reverse()
    assert next(rvit) == "D"
    assert next(rvit) == "C"
    assert rvit.prev() == "C"
    g2.remove_vertex_at(rvit)
    assert list(g2.cvertices()) == ["A", "B", "D"]
    assert rvit.next() == "B"

    # Remove edge via EdgeIterator and IncidentEdgeIterator
    g3 = make_sample_graph()
    eit = g3.edges()
    assert next(eit) == Edge("A", "B")
    assert next(eit) == Edge("A", "C")
    g3.remove_edge_at(eit)
    assert not g3.has_edge("A", "C")
    assert next(eit) == Edge("B", "C")

    inc_it = g3.incident_edges("C")
    assert next(inc_it) == Edge("C", "B")
    inc_it.remove()
    assert not g3.has_edge("B", "C")
    assert next(inc_it) == Edge("C", "D")

    # Remove adjacent vertex via AdjacentVertexIterator
    g4 = make_sample_graph()
    adj_it = g4.adjacent_vertices("C")
    assert next(adj_it) == "A"
    adj_it.remove()
    assert not g4.has_vertex("A")
    assert next(adj_it) == "B"

    # Const iterators must reject remove()
    for cit in (
        g4.cvertices(),
        g4.cedges(),
        g4.cincident_edges("C"),
        g4.cadjacent_vertices("C"),
    ):
        assert cit.is_const()
        next(cit)
        with pytest.raises(ReadOnlyIteratorError):
            cit.remove()

    # Iterator errors: remove before advance, stale iterator, foreign graph iterator
    fresh_vit = g4.vertices()
    with pytest.raises(GraphIteratorError):
        fresh_vit.remove()
    fresh_eit = g4.edges()
    with pytest.raises(GraphIteratorError):
        fresh_eit.remove()
    fresh_inc = g4.incident_edges("C")
    with pytest.raises(GraphIteratorError):
        fresh_inc.remove()
    fresh_adj = g4.adjacent_vertices("C")
    with pytest.raises(GraphIteratorError):
        fresh_adj.remove()

    # External mutation invalidates iterator
    g4.add_vertex("X")
    with pytest.raises(GraphIteratorError):
        next(fresh_vit)

    # Foreign graph iterator & type checks
    other = make_sample_graph()
    with pytest.raises(GraphIteratorError):
        g4.remove_vertex_at(other.vertices())
    with pytest.raises(GraphIteratorError):
        g4.remove_edge_at(other.edges())
    with pytest.raises(TypeError):
        g4.remove_vertex_at("bad")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        g4.remove_edge_at("bad")  # type: ignore[arg-type]


def test_str_repr_and_generic_algorithms_and_custom_objects():
    g = make_sample_graph()
    text = str(g)
    assert "UndirectedGraph(vertices=4, edges=4):" in text
    assert "'C': ['A', 'B', 'D']" in text
    assert "UndirectedGraph(vertices=" in repr(g)

    visited: list[str] = []
    for_each(g.cvertices(), visited.append)
    assert visited == ["A", "B", "C", "D"]
    assert find_if(g.cvertices(), lambda v: g.vertex_degree(v) == 3) == "C"
    assert find_if(g.cvertices(), lambda v: v == "Z") is None
    assert count_if(g.cvertices(), lambda v: g.vertex_degree(v) >= 2) == 3
    assert collect(g.cedges()) == [
        Edge("A", "B"),
        Edge("A", "C"),
        Edge("B", "C"),
        Edge("C", "D"),
    ]

    # Graph with unhashable custom objects (Asset)
    btc = Asset(1500.0, 4, "BTC")
    bond = Asset(2500.0, 2, "Bond")
    cash = Asset(500.0, 1, "Cash")
    ag: UndirectedGraph[Asset] = UndirectedGraph([btc, bond, cash], [(btc, bond), (bond, cash)])
    assert ag.has_vertex(Asset(1500.0, 4, "BTC"))
    assert ag.has_edge(btc, bond)
    assert ag.vertex_degree(bond) == 2
    assert ag.edge_degree(btc, bond) == 1
