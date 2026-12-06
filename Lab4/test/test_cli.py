"""Unit tests for the Lab 4 console menu CLI."""

from cli import CLI, run_cli


def run_cli_with_inputs(inputs: list[str]) -> list[str]:
    it = iter(inputs)
    outputs: list[str] = []
    cli = CLI(input_fn=lambda prompt: next(it), output_fn=outputs.append)
    cli.run()
    return outputs


def test_cli_showcase_and_exit():
    outputs = run_cli_with_inputs(["99", "3", "0"])
    joined = "\n".join(outputs)
    assert "Invalid option" in joined
    assert "Bubble sort list[int]" in joined
    assert "Patience sort array('d') desc" in joined
    assert "UndirectedGraph(vertices=4, edges=4):" in joined
    assert "Goodbye." in joined


def test_cli_sorting_menu():
    outputs = run_cli_with_inputs(
        [
            "1",  # Sorting menu
            "9",  # invalid
            "1",
            "1",
            "5 2 8 1",
            "1",
            "n",  # list int bubble asc
            "1",
            "2",
            "3.5 1.2",
            "2",
            "y",  # list float patience desc
            "1",
            "3",
            "pear apple",
            "2",
            "n",  # list str patience asc
            "1",
            "1",
            "",  # empty input
            "1",
            "9",
            "1 2",  # bad kind
            "1",
            "1",
            "abc",  # bad int parse
            "1",
            "1",
            "1 2",
            "9",  # bad algorithm
            "2",
            "1",
            "4 1 3",
            "1",
            "n",  # array int bubble
            "2",
            "2",
            "2.5 1.5",
            "2",
            "y",  # array double patience desc
            "2",
            "1",
            "",  # empty array
            "2",
            "9",
            "1 2",  # bad array kind
            "2",
            "1",
            "bad",  # bad array parse
            "2",
            "1",
            "1 2",
            "9",  # bad algo
            "3",
            "y",
            "ETH",
            "2000",
            "3",
            "n",
            "2",
            "2",
            "n",  # assets patience by value
            "3",
            "y",
            "BAD",
            "badnum",
            "n",
            "9",  # bad asset input + bad key
            "3",
            "n",
            "1",
            "9",  # assets bad algo
            "3",
            "n",
            "4",
            "1",
            "y",  # assets bubble by name desc
            "0",  # back
            "0",  # exit
        ]
    )
    joined = "\n".join(outputs)
    assert "Sorted result:   [1, 2, 5, 8]" in joined
    assert "Sorted array('i'): [1, 3, 4]" in joined
    assert "Sorted array('d'): [2.5, 1.5]" in joined
    assert "ETH" in joined


def test_cli_graph_menu():
    outputs = run_cli_with_inputs(
        [
            "2",  # Graph menu
            "99",  # invalid option
            "1",  # load sample graph
            "2",
            "E",  # add vertex E
            "2",
            "E",  # duplicate vertex -> GraphError
            "4",
            "D",
            "E",  # add edge (D, E)
            "6",
            "C",
            "D",  # query C and edge (C, D)
            "7",
            "",  # iterators demo (Enter -> default first vertex)
            "8",
            "1",
            "E",  # remove vertex E via iterator
            "8",
            "1",
            "MISSING",  # vertex not found
            "8",
            "2",
            "C",
            "D",  # remove edge (C, D) via iterator
            "8",
            "2",
            "A",
            "D",  # edge not found
            "8",
            "9",  # invalid remove choice
            "5",
            "A",
            "B",  # remove edge (A, B)
            "3",
            "D",  # remove vertex D
            "9",
            "1",  # copy & compare
            "9",
            "2",  # assign_from
            "9",
            "3",  # clear
            "9",
            "9",  # invalid choice
            "10",  # print empty graph
            "0",  # back
            "0",  # exit
        ]
    )
    joined = "\n".join(outputs)
    assert "Added vertex 'E'." in joined
    assert "Graph error:" in joined
    assert "Added edge ('D', 'E')." in joined
    assert "vertex_degree('C') = 3" in joined
    assert "Bidirectional vertex walk" in joined
    assert "Removed vertex 'E' via VertexIterator." in joined
    assert "Removed edge Edge(first='C', second='D') via EdgeIterator." in joined
    assert "cloned == original: True" in joined
    assert "Cleared graph. is_empty=True" in joined
    assert "UndirectedGraph(empty)" in joined


def test_run_cli_wrapper(monkeypatch):
    inputs = iter(["0"])
    outputs: list[str] = []
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))
    monkeypatch.setattr(
        "builtins.print", lambda *args, **kwargs: outputs.append(" ".join(map(str, args)))
    )
    run_cli()
    assert any("Goodbye." in line for line in outputs)
