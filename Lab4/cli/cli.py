"""Interactive console menu demonstrating generic sorting and undirected graph."""

from __future__ import annotations

import array
from collections.abc import Callable
from typing import Any

from graph import GraphError, UndirectedGraph, count_if, for_each
from sorting import Asset, bubble_sort, patience_sort, patience_sort_inplace

EXIT_CHOICE = "0"
BUBBLE_ALGO = "1"
PATIENCE_ALGO = "2"

SAMPLE_VERTICES = ("A", "B", "C", "D")
SAMPLE_EDGES = (("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"))
SHOWCASE_INT_LIST = (42, 7, 19, 3, 19, 1)
SHOWCASE_DOUBLE_ARRAY = (3.5, 1.2, 4.8, 0.9)
SHOWCASE_QUERY_VERTEX = "C"
SHOWCASE_QUERY_EDGE = ("A", "C")
SHOWCASE_DEGREE_THRESHOLD = 2

LIST_PARSERS: dict[str, Callable[[str], Any]] = {
    "1": int,
    "2": float,
    "3": str,
}

ARRAY_TYPES: dict[str, tuple[str, Callable[[str], Any]]] = {
    "1": ("i", int),
    "2": ("d", float),
}

ASSET_KEYS: dict[str, Callable[[Asset], Any] | None] = {
    "1": None,
    "2": lambda asset: asset.dollar_equivalent,
    "3": lambda asset: asset.risk_lvl,
    "4": lambda asset: asset.name,
}


def default_sample_assets() -> list[Asset]:
    """Return a fresh list of sample financial assets for sorting demos."""
    return [
        Asset(dollar_equivalent=1500.0, risk_lvl=4, name="BTC"),
        Asset(dollar_equivalent=500.0, risk_lvl=1, name="Cash"),
        Asset(dollar_equivalent=2500.0, risk_lvl=2, name="Treasury Bond"),
        Asset(dollar_equivalent=1500.0, risk_lvl=3, name="AAPL"),
    ]


class CLI:
    """Console menu controller for Lab 4 (Task 1: Sorting, Task 2: UndirectedGraph)."""

    def __init__(
        self,
        input_fn: Callable[[str], str] | None = None,
        output_fn: Callable[[str], None] | None = None,
    ) -> None:
        self._input = input_fn
        self._output = output_fn
        self._graph: UndirectedGraph[str] = UndirectedGraph()

    def _ask(self, prompt: str) -> str:
        reader = self._input if self._input is not None else input
        return reader(prompt).strip()

    def _say(self, text: str = "") -> None:
        writer = self._output if self._output is not None else print
        writer(text)

    def _run_menu(
        self,
        header_fn: Callable[[], None],
        actions: dict[str, Callable[[], None]],
        on_error: Callable[[Exception], None] | None = None,
    ) -> None:
        """Generic menu loop dispatching options until EXIT_CHOICE is entered."""
        while True:
            header_fn()
            choice = self._ask("Select option: ")
            if choice == EXIT_CHOICE:
                break
            action = actions.get(choice)
            if action is None:
                self._say("Invalid option. Please try again.")
                continue
            self._execute_action(action, on_error)

    def _execute_action(
        self,
        action: Callable[[], None],
        on_error: Callable[[Exception], None] | None,
    ) -> None:
        if on_error is None:
            action()
            return
        try:
            action()
        except GraphError as exc:
            on_error(exc)

    def run(self) -> None:
        """Run the main console menu loop."""
        actions: dict[str, Callable[[], None]] = {
            "1": self._sorting_menu,
            "2": self._graph_menu,
            "3": self.run_showcase,
        }
        self._run_menu(self._print_main_header, actions)
        self._say("Goodbye.")

    def _print_main_header(self) -> None:
        self._say("\n=== Lab 4: Generic Programming (Variant 1) ===")
        self._say("1. Task 1: Sorting (Bubble Sort & Patience Sort)")
        self._say("2. Task 2: Undirected Graph (Adjacency Matrix)")
        self._say("3. Run Full Automated Showcase")
        self._say("0. Exit")

    # --- Task 1: Sorting ---

    def _sorting_menu(self) -> None:
        actions: dict[str, Callable[[], None]] = {
            "1": self._sort_builtin_list,
            "2": self._sort_array,
            "3": self._sort_assets,
        }
        self._run_menu(self._print_sorting_header, actions)

    def _print_sorting_header(self) -> None:
        self._say("\n--- Task 1: Sorting ---")
        self._say("1. Sort built-in list (int / float / str)")
        self._say("2. Sort array.array (int / float)")
        self._say("3. Sort custom Asset objects")
        self._say("0. Back")

    def _choose_algorithm_and_order(self) -> tuple[str, bool] | None:
        algo = self._ask("Algorithm (1=Bubble Sort, 2=Patience Sort): ")
        if algo not in {BUBBLE_ALGO, PATIENCE_ALGO}:
            self._say("Unknown algorithm selection.")
            return None
        descending = self._ask("Descending? (y/N): ").lower() == "y"
        return algo, descending

    def _parse_sequence(self, parser: Callable[[str], Any]) -> list[Any] | None:
        raw = self._ask("Enter space-separated values: ")
        if not raw:
            self._say("Empty input; sorting empty sequence -> []")
            return None
        try:
            return [parser(token) for token in raw.split()]
        except ValueError as exc:
            self._say(f"Input parse error: {exc}")
            return None

    def _sort_builtin_list(self) -> None:
        parser = LIST_PARSERS.get(self._ask("Element type (1=int, 2=float, 3=str): "))
        if parser is None:
            self._say("Unknown element type.")
            return
        items = self._parse_sequence(parser)
        cfg = self._choose_algorithm_and_order() if items is not None else None
        if items is None or cfg is None:
            return

        algo, descending = cfg
        expected = sorted(items, reverse=descending)
        if algo == BUBBLE_ALGO:
            bubble_sort(items, descending=descending)
            result = items
        else:
            result = patience_sort(items, descending=descending)

        self._say(f"Sorted result:   {result}")
        self._say(f"Python sorted(): {expected}")

    def _sort_array(self) -> None:
        spec = ARRAY_TYPES.get(self._ask("Array typecode (1=int 'i', 2=double 'd'): "))
        if spec is None:
            self._say("Unknown array type.")
            return
        typecode, parser = spec
        values = self._parse_sequence(parser)
        cfg = self._choose_algorithm_and_order() if values is not None else None
        if values is None or cfg is None:
            return

        arr: array.array[Any] = array.array(typecode, values)
        algo, descending = cfg
        if algo == BUBBLE_ALGO:
            bubble_sort(arr, descending=descending)
        else:
            patience_sort_inplace(arr, descending=descending)
        self._say(f"Sorted array({arr.typecode!r}): {list(arr)}")

    def _prompt_extra_assets(self, assets: list[Asset]) -> None:
        while self._ask("Add custom Asset? (y/N): ").lower() == "y":
            name = self._ask("Asset name: ")
            try:
                val = float(self._ask("Dollar equivalent: "))
                risk = int(self._ask("Risk level (int): "))
                assets.append(Asset(dollar_equivalent=val, risk_lvl=risk, name=name))
            except ValueError as exc:
                self._say(f"Invalid numeric input: {exc}")

    def _sort_assets(self) -> None:
        assets = default_sample_assets()
        self._prompt_extra_assets(assets)
        key_choice = self._ask("Sort key (1=default, 2=dollar_equivalent, 3=risk_lvl, 4=name): ")
        if key_choice not in ASSET_KEYS:
            self._say("Unknown key selection.")
            return
        cfg = self._choose_algorithm_and_order()
        if cfg is None:
            return
        algo, descending = cfg
        key_fn = ASSET_KEYS[key_choice]
        if algo == BUBBLE_ALGO:
            bubble_sort(assets, key=key_fn, descending=descending)
        else:
            assets = patience_sort(assets, key=key_fn, descending=descending)
        self._say("Sorted Assets:")
        for_each(assets, lambda asset: self._say(f"  {asset}"))

    # --- Task 2: Undirected Graph ---

    def _graph_menu(self) -> None:
        actions: dict[str, Callable[[], None]] = {
            "1": self._load_sample_graph,
            "2": self._add_vertex_prompt,
            "3": self._remove_vertex_prompt,
            "4": self._add_edge_prompt,
            "5": self._remove_edge_prompt,
            "6": self._graph_queries,
            "7": self._graph_iterators_demo,
            "8": self._graph_remove_via_iterator,
            "9": self._graph_copy_compare_clear,
            "10": lambda: self._say(str(self._graph)),
        }
        self._run_menu(
            self._print_graph_header,
            actions,
            on_error=lambda exc: self._say(f"Graph error: {exc}"),
        )

    def _print_graph_header(self) -> None:
        self._say("\n--- Task 2: Undirected Graph (Adjacency Matrix) ---")
        self._say(
            f"Current graph: vertices={self._graph.vertex_count()}, "
            f"edges={self._graph.edge_count()}, empty={self._graph.is_empty()}"
        )
        self._say("1. Load sample graph  2. Add vertex     3. Remove vertex")
        self._say("4. Add edge           5. Remove edge    6. Query vertex/edge/degrees")
        self._say("7. Iterators demo     8. Remove via it  9. Copy/assign/compare/clear")
        self._say("10. Print graph       0. Back")

    def _load_sample_graph(self) -> None:
        self._graph = UndirectedGraph(vertices=SAMPLE_VERTICES, edges=SAMPLE_EDGES)
        self._say("Loaded sample graph:")
        self._say(str(self._graph))

    def _add_vertex_prompt(self) -> None:
        vertex = self._ask("Vertex name: ")
        self._graph.add_vertex(vertex)
        self._say(f"Added vertex {vertex!r}.")

    def _remove_vertex_prompt(self) -> None:
        vertex = self._ask("Vertex name to remove: ")
        self._graph.remove_vertex(vertex)
        self._say(f"Removed vertex {vertex!r}.")

    def _add_edge_prompt(self) -> None:
        u = self._ask("First vertex: ")
        v = self._ask("Second vertex: ")
        self._graph.add_edge(u, v)
        self._say(f"Added edge ({u!r}, {v!r}).")

    def _remove_edge_prompt(self) -> None:
        u = self._ask("First vertex: ")
        v = self._ask("Second vertex: ")
        self._graph.remove_edge(u, v)
        self._say(f"Removed edge ({u!r}, {v!r}).")

    def _graph_queries(self) -> None:
        v = self._ask("Vertex to inspect: ")
        self._say(f"has_vertex({v!r}) = {self._graph.has_vertex(v)}")
        if self._graph.has_vertex(v):
            self._say(f"vertex_degree({v!r}) = {self._graph.vertex_degree(v)}")
        u = self._ask("Second vertex for edge check (optional, Enter to skip): ")
        if u:
            exists = self._graph.has_edge(v, u)
            self._say(f"has_edge({v!r}, {u!r}) = {exists}")
            if exists:
                self._say(f"edge_degree({v!r}, {u!r}) = {self._graph.edge_degree(v, u)}")

    def _print_vertex_neighborhood(self) -> None:
        if self._graph.is_empty():
            return
        v = self._ask("Vertex for incident/adjacent iterators (Enter for first): ")
        anchor = v if v else next(self._graph.cvertices())
        inc = list(self._graph.cincident_edges(anchor))
        adj = list(self._graph.cadjacent_vertices(anchor))
        radj = list(self._graph.cradjacent_vertices(anchor))
        self._say(f"Incident edges of {anchor!r}:    {inc}")
        self._say(f"Adjacent vertices of {anchor!r}: {adj}")
        self._say(f"Reverse adjacent of {anchor!r}:  {radj}")

    def _graph_iterators_demo(self) -> None:
        self._say(f"Vertices (const forward): {list(self._graph.cvertices())}")
        self._say(f"Vertices (const reverse): {list(self._graph.crvertices())}")
        self._say(f"Edges (const forward):    {list(self._graph.cedges())}")
        self._say(f"Edges (const reverse):    {list(self._graph.credges())}")

        it = self._graph.vertices()
        forward_walk = [next(it) for _ in range(self._graph.vertex_count())]
        backward_walk = [it.prev() for _ in range(self._graph.vertex_count())]
        self._say(f"Bidirectional vertex walk forward={forward_walk}, backward={backward_walk}")
        self._print_vertex_neighborhood()

    def _remove_vertex_via_iterator(self) -> None:
        target = self._ask("Vertex to remove via VertexIterator: ")
        it = self._graph.vertices()
        while it.has_next():
            if next(it) == target:
                it.remove()
                self._say(f"Removed vertex {target!r} via VertexIterator.")
                return
        self._say(f"Vertex {target!r} not found.")

    def _remove_edge_via_iterator(self) -> None:
        u = self._ask("Edge first vertex: ")
        v = self._ask("Edge second vertex: ")
        eit = self._graph.edges()
        while eit.has_next():
            edge = next(eit)
            if {edge.first, edge.second} == {u, v}:
                eit.remove()
                self._say(f"Removed edge {edge} via EdgeIterator.")
                return
        self._say(f"Edge ({u!r}, {v!r}) not found.")

    def _graph_remove_via_iterator(self) -> None:
        kind = self._ask("Remove via iterator (1=vertex, 2=edge): ")
        if kind == "1":
            self._remove_vertex_via_iterator()
        elif kind == "2":
            self._remove_edge_via_iterator()
        else:
            self._say("Invalid choice.")

    def _graph_copy_compare_clear(self) -> None:
        op = self._ask("Operation (1=copy & compare, 2=assign_from copy, 3=clear): ")
        if op == "1":
            cloned = self._graph.copy()
            self._say(f"cloned == original: {cloned == self._graph}")
            self._say(f"cloned <= original: {cloned <= self._graph}")
            self._say(f"cloned < original:  {cloned < self._graph}")
        elif op == "2":
            other: UndirectedGraph[str] = UndirectedGraph()
            other.assign_from(self._graph)
            self._say(f"Assigned into new graph: equal={other == self._graph}")
        elif op == "3":
            self._graph.clear()
            self._say(f"Cleared graph. is_empty={self._graph.is_empty()}")
        else:
            self._say("Invalid choice.")

    # --- Automated full showcase ---

    def run_showcase(self) -> None:
        """Demonstrate all Task 1 and Task 2 capabilities non-interactively."""
        self._showcase_sorting()
        self._showcase_graph()

    def _showcase_sorting(self) -> None:
        self._say("\n=== Showcase: Task 1 (Sorting) ===")
        nums_list = list(SHOWCASE_INT_LIST)
        bubble_sort(nums_list)
        self._say(f"Bubble sort list[int]:   {nums_list}")

        nums_arr = array.array("d", SHOWCASE_DOUBLE_ARRAY)
        patience_sort_inplace(nums_arr, descending=True)
        self._say(f"Patience sort array('d') desc: {list(nums_arr)}")

        sorted_assets = patience_sort(default_sample_assets(), key=lambda asset: asset.risk_lvl)
        self._say(f"Patience sort Asset by risk:   {[asset.name for asset in sorted_assets]}")

    def _showcase_graph(self) -> None:
        self._say("\n=== Showcase: Task 2 (UndirectedGraph) ===")
        demo: UndirectedGraph[str] = UndirectedGraph(vertices=SAMPLE_VERTICES, edges=SAMPLE_EDGES)
        self._say(str(demo))
        self._say(
            f"Vertex {SHOWCASE_QUERY_VERTEX!r} degree: {demo.vertex_degree(SHOWCASE_QUERY_VERTEX)}"
        )
        u, v = SHOWCASE_QUERY_EDGE
        self._say(f"Edge ({u!r}, {v!r}) degree: {demo.edge_degree(u, v)}")
        high_deg = count_if(
            demo.cvertices(), lambda vert: demo.vertex_degree(vert) >= SHOWCASE_DEGREE_THRESHOLD
        )
        self._say(f"Vertices with degree >= {SHOWCASE_DEGREE_THRESHOLD} (via count_if): {high_deg}")
        collected: list[str] = []
        for_each(demo.crvertices(), collected.append)
        self._say(f"Reverse const vertex traversal: {collected}")


def run_cli() -> None:
    """Entry point function to start the interactive CLI."""
    CLI().run()
