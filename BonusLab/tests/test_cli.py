"""Unit tests for the separated CLI interface."""

from bonus_lab.cli import (
    OPTION_ADD_EDGE,
    OPTION_BUILD_TREE,
    OPTION_EXIT,
    OPTION_FIND_PATH,
    OPTION_RUN_DFS,
    OPTION_SEARCH_PATTERN,
    OPTION_SHOW_GRAPH,
    OPTION_SHOW_TREE,
    run_cli,
)


def _run_session(inputs: list[str]) -> list[str]:
    """Execute run_cli with scripted inputs and return all printed lines."""
    iterator = iter(inputs)
    outputs: list[str] = []

    def fake_input(prompt: str) -> str:
        del prompt
        return next(iterator)

    run_cli(read_input=fake_input, write_output=outputs.append)
    return outputs


def test_cli_suffix_tree_workflow() -> None:
    """CLI builds a suffix tree, searches patterns, and prints tree structure."""
    outputs = _run_session(
        [
            OPTION_SEARCH_PATTERN,
            OPTION_SHOW_TREE,
            OPTION_BUILD_TREE,
            "",
            OPTION_BUILD_TREE,
            "banana",
            OPTION_SEARCH_PATTERN,
            "ana",
            OPTION_SEARCH_PATTERN,
            "xyz",
            OPTION_SHOW_TREE,
            OPTION_EXIT,
        ]
    )
    joined = "\n".join(outputs)
    assert "Suffix tree is empty. Build it first." in joined
    assert "Error: Text must not be empty." in joined
    assert "Indexed 'banana' (7 suffixes)." in joined
    assert "Found at indices: [1, 3]" in joined
    assert "Pattern not found." in joined
    assert "(root)" in joined
    assert "Goodbye." in joined


def test_cli_graph_dfs_workflow() -> None:
    """CLI adds edges, runs DFS, finds paths, and displays the graph."""
    outputs = _run_session(
        [
            OPTION_SHOW_GRAPH,
            OPTION_ADD_EDGE,
            "",
            "B",
            OPTION_ADD_EDGE,
            "A",
            "B",
            OPTION_ADD_EDGE,
            "B",
            "C",
            OPTION_ADD_EDGE,
            "D",
            "E",
            OPTION_RUN_DFS,
            "Z",
            OPTION_RUN_DFS,
            "A",
            OPTION_FIND_PATH,
            "Z",
            "C",
            OPTION_FIND_PATH,
            "A",
            "C",
            OPTION_FIND_PATH,
            "A",
            "E",
            OPTION_SHOW_GRAPH,
            "99",
            OPTION_EXIT,
        ]
    )
    joined = "\n".join(outputs)
    assert "Graph is empty." in joined
    assert "Error: Vertex name must not be empty." in joined
    assert "Added edge: A <-> B" in joined
    assert "Error: Unknown start vertex: Z" in joined
    assert "DFS visit order: A -> B -> C" in joined
    assert "Path found: A -> B -> C" in joined
    assert "No path exists." in joined
    assert "A: [B]" in joined
    assert "Unknown option. Please try again." in joined
