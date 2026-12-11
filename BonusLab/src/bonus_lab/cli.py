"""Console menu interface for Suffix Tree and Graph DFS operations."""

from collections.abc import Callable
from dataclasses import dataclass, field

from bonus_lab.dfs import Graph, depth_first_search, find_path_dfs
from bonus_lab.suffix_tree import SuffixTree

OPTION_BUILD_TREE = "1"
OPTION_SEARCH_PATTERN = "2"
OPTION_SHOW_TREE = "3"
OPTION_ADD_EDGE = "4"
OPTION_RUN_DFS = "5"
OPTION_FIND_PATH = "6"
OPTION_SHOW_GRAPH = "7"
OPTION_EXIT = "0"

MENU_LINES = (
    "\n=== Suffix Tree & DFS Console ===",
    f"{OPTION_BUILD_TREE}. Build suffix tree from text",
    f"{OPTION_SEARCH_PATTERN}. Search substring in suffix tree",
    f"{OPTION_SHOW_TREE}. Show suffix tree structure",
    f"{OPTION_ADD_EDGE}. Add graph edge",
    f"{OPTION_RUN_DFS}. Run DFS traversal",
    f"{OPTION_FIND_PATH}. Find path with DFS",
    f"{OPTION_SHOW_GRAPH}. Show graph adjacency list",
    f"{OPTION_EXIT}. Exit",
)

InputFunc = Callable[[str], str]
OutputFunc = Callable[[str], None]


@dataclass
class AppState:
    """Mutable session state for the interactive console."""

    suffix_tree: SuffixTree | None = None
    graph: Graph = field(default_factory=Graph)


def _handle_build_tree(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Prompt for text and build a new suffix tree."""
    text = read_input("Enter text to index: ").strip()
    try:
        state.suffix_tree = SuffixTree(text)
    except ValueError as error:
        write_output(f"Error: {error}")
        return
    write_output(f"Indexed '{text}' ({len(state.suffix_tree.list_suffixes())} suffixes).")


def _handle_search_pattern(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Search for a substring in the current suffix tree."""
    if state.suffix_tree is None:
        write_output("Suffix tree is empty. Build it first.")
        return
    pattern = read_input("Enter pattern to search: ")
    matches = state.suffix_tree.find_all(pattern)
    if not matches:
        write_output("Pattern not found.")
        return
    write_output(f"Found at indices: {matches}")


def _handle_show_tree(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Display the suffix tree edges and all suffixes."""
    del read_input
    if state.suffix_tree is None:
        write_output("Suffix tree is empty. Build it first.")
        return
    for line in state.suffix_tree.format_tree():
        write_output(line)


def _handle_add_edge(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Prompt for two vertices and add an edge to the graph."""
    source = read_input("Source vertex: ").strip()
    target = read_input("Target vertex: ").strip()
    try:
        state.graph.add_edge(source, target)
    except ValueError as error:
        write_output(f"Error: {error}")
        return
    write_output(f"Added edge: {source} <-> {target}")


def _handle_run_dfs(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Run depth-first search from a chosen start vertex."""
    start_vertex = read_input("Start vertex: ").strip()
    try:
        order = depth_first_search(state.graph, start_vertex)
    except ValueError as error:
        write_output(f"Error: {error}")
        return
    write_output(f"DFS visit order: {' -> '.join(order)}")


def _handle_find_path(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Find a path between two vertices using DFS."""
    start_vertex = read_input("Start vertex: ").strip()
    target_vertex = read_input("Target vertex: ").strip()
    try:
        path = find_path_dfs(state.graph, start_vertex, target_vertex)
    except ValueError as error:
        write_output(f"Error: {error}")
        return
    if path is None:
        write_output("No path exists.")
        return
    write_output(f"Path found: {' -> '.join(path)}")


def _handle_show_graph(state: AppState, read_input: InputFunc, write_output: OutputFunc) -> None:
    """Print every vertex and its neighbors."""
    del read_input
    vertices = state.graph.vertices()
    if not vertices:
        write_output("Graph is empty.")
        return
    for vertex in vertices:
        neighbors = ", ".join(state.graph.neighbors(vertex))
        write_output(f"{vertex}: [{neighbors}]")


ACTION_HANDLERS = {
    OPTION_BUILD_TREE: _handle_build_tree,
    OPTION_SEARCH_PATTERN: _handle_search_pattern,
    OPTION_SHOW_TREE: _handle_show_tree,
    OPTION_ADD_EDGE: _handle_add_edge,
    OPTION_RUN_DFS: _handle_run_dfs,
    OPTION_FIND_PATH: _handle_find_path,
    OPTION_SHOW_GRAPH: _handle_show_graph,
}


def run_cli(read_input: InputFunc = input, write_output: OutputFunc = print) -> None:
    """Run the interactive menu loop until the user chooses exit."""
    state = AppState()
    while True:
        for line in MENU_LINES:
            write_output(line)
        choice = read_input("Choose an option: ").strip()
        if choice == OPTION_EXIT:
            write_output("Goodbye.")
            return
        handler = ACTION_HANDLERS.get(choice)
        if handler is None:
            write_output("Unknown option. Please try again.")
            continue
        handler(state, read_input, write_output)


def main() -> None:
    """Console entry point."""
    run_cli()
