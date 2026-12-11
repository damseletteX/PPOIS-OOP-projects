"""Unit tests for the SuffixTree implementation."""

import pytest

from bonus_lab.suffix_tree import SuffixTree


def test_build_rejects_empty_text() -> None:
    """Empty input should raise a ValueError."""
    with pytest.raises(ValueError, match="empty"):
        SuffixTree("")


def test_build_rejects_terminal_symbol() -> None:
    """Input containing the reserved terminal symbol should raise a ValueError."""
    with pytest.raises(ValueError, match="terminal"):
        SuffixTree("abc$def")


def test_find_all_and_contains_on_banana() -> None:
    """Exact substring search should return all sorted match indices."""
    tree = SuffixTree("banana")
    assert tree.contains("ana") is True
    assert tree.find_all("ana") == [1, 3]
    assert tree.find_all("ban") == [0]
    assert tree.find_all("na") == [2, 4]
    assert tree.find_all("a") == [1, 3, 5]
    assert tree.contains("apple") is False
    assert tree.find_all("apple") == []


def test_find_all_edge_cases() -> None:
    """Empty pattern, terminal symbol, and partial edge mismatches return no matches."""
    tree = SuffixTree("abacaba")
    assert tree.find_all("") == []
    assert tree.find_all("ab$") == []
    assert tree.find_all("abacaba!") == []
    assert tree.find_all("abax") == []
    assert tree.find_all("aba") == [0, 4]


def test_repeated_characters_and_single_char() -> None:
    """Repeated characters require multi-level edge splits."""
    single_tree = SuffixTree("x")
    assert single_tree.find_all("x") == [0]
    assert single_tree.list_suffixes() == ["x$", "$"]

    repeated_tree = SuffixTree("aaaa")
    assert repeated_tree.find_all("aa") == [0, 1, 2]
    assert repeated_tree.find_all("aaaa") == [0]
    assert repeated_tree.find_all("aaaaa") == []


def test_list_suffixes_and_format_tree() -> None:
    """Suffix listing and formatted tree output include all suffixes."""
    tree = SuffixTree("aba")
    assert tree.list_suffixes() == ["aba$", "ba$", "a$", "$"]
    rendered = "\n".join(tree.format_tree())
    assert "(root)" in rendered
    assert "|-- a" in rendered
    assert "|-- ba$ [0]" in rendered
    assert "|-- ba$ [1]" in rendered
