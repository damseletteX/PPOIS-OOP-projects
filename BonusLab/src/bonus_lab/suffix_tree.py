"""Minimal compressed Suffix Tree implementation."""

from dataclasses import dataclass, field

TERMINAL_SYMBOL = "$"
INDENT_UNIT = "  "
INITIAL_TREE_DEPTH = 1


@dataclass
class SuffixTreeNode:
    """Node in a compressed suffix tree."""

    edge_label: str = ""
    suffix_index: int | None = None
    children: dict[str, "SuffixTreeNode"] = field(default_factory=dict)


def _common_prefix_length(first_text: str, second_text: str) -> int:
    """Return the length of the longest common prefix of two strings."""
    limit = min(len(first_text), len(second_text))
    matched_length = 0
    while matched_length < limit and first_text[matched_length] == second_text[matched_length]:
        matched_length += 1
    return matched_length


class SuffixTree:
    """Compressed suffix tree for exact substring search."""

    def __init__(self, text: str) -> None:
        """Build a suffix tree for the given non-empty text."""
        if not text:
            raise ValueError("Text must not be empty.")
        if TERMINAL_SYMBOL in text:
            raise ValueError(f"Text must not contain terminal symbol '{TERMINAL_SYMBOL}'.")
        self.source_text = text
        self.indexed_text = f"{text}{TERMINAL_SYMBOL}"
        self.root = SuffixTreeNode()
        for start_index in range(len(self.indexed_text)):
            self._insert_suffix(start_index)

    def _insert_suffix(self, start_index: int) -> None:
        """Insert a single suffix starting at start_index into the tree."""
        remaining_suffix = self.indexed_text[start_index:]
        current_node = self.root
        while remaining_suffix:
            first_char = remaining_suffix[0]
            if first_char not in current_node.children:
                new_leaf = SuffixTreeNode(edge_label=remaining_suffix, suffix_index=start_index)
                current_node.children[first_char] = new_leaf
                return
            child_node = current_node.children[first_char]
            prefix_length = _common_prefix_length(remaining_suffix, child_node.edge_label)
            if prefix_length < len(child_node.edge_label):
                self._split_edge(current_node, child_node, prefix_length, remaining_suffix, start_index)
                return
            current_node = child_node
            remaining_suffix = remaining_suffix[prefix_length:]

    def _split_edge(
        self,
        parent_node: SuffixTreeNode,
        child_node: SuffixTreeNode,
        split_index: int,
        remaining_suffix: str,
        start_index: int,
    ) -> None:
        """Split child_node's incoming edge at split_index and attach the new suffix leaf."""
        shared_prefix = child_node.edge_label[:split_index]
        old_suffix_part = child_node.edge_label[split_index:]
        new_suffix_part = remaining_suffix[split_index:]
        split_node = SuffixTreeNode(edge_label=shared_prefix)
        child_node.edge_label = old_suffix_part
        split_node.children[old_suffix_part[0]] = child_node
        split_node.children[new_suffix_part[0]] = SuffixTreeNode(
            edge_label=new_suffix_part,
            suffix_index=start_index,
        )
        parent_node.children[shared_prefix[0]] = split_node

    def contains(self, pattern: str) -> bool:
        """Return True if pattern occurs in the indexed text."""
        return len(self.find_all(pattern)) > 0

    def find_all(self, pattern: str) -> list[int]:
        """Return sorted starting indices where pattern occurs in the indexed text."""
        if not pattern or TERMINAL_SYMBOL in pattern:
            return []
        matched_node = self._find_subtree_node(pattern)
        if matched_node is None:
            return []
        indices = self._collect_suffix_indices(matched_node)
        return sorted(indices)

    def _find_subtree_node(self, pattern: str) -> SuffixTreeNode | None:
        """Traverse edges matching pattern and return the terminal node of the match."""
        current_node = self.root
        remaining_pattern = pattern
        while remaining_pattern:
            child_node = current_node.children.get(remaining_pattern[0])
            if child_node is None:
                return None
            prefix_length = _common_prefix_length(remaining_pattern, child_node.edge_label)
            if prefix_length == len(remaining_pattern):
                return child_node
            if prefix_length < len(child_node.edge_label):
                return None
            remaining_pattern = remaining_pattern[prefix_length:]
            current_node = child_node
        return current_node

    def _collect_suffix_indices(self, start_node: SuffixTreeNode) -> list[int]:
        """Collect all leaf suffix indices within the subtree rooted at start_node."""
        indices: list[int] = []
        stack: list[SuffixTreeNode] = [start_node]
        while stack:
            node = stack.pop()
            if node.suffix_index is not None:
                indices.append(node.suffix_index)
            for child_node in node.children.values():
                stack.append(child_node)
        return indices

    def list_suffixes(self) -> list[str]:
        """Return all indexed suffixes ordered by their starting index."""
        indices = sorted(self._collect_suffix_indices(self.root))
        return [self.indexed_text[index:] for index in indices]

    def format_tree(self) -> list[str]:
        """Return human-readable lines representing the tree structure."""
        lines: list[str] = ["(root)"]
        self._append_tree_lines(self.root, INITIAL_TREE_DEPTH, lines)
        return lines

    def _append_tree_lines(self, node: SuffixTreeNode, depth: int, lines: list[str]) -> None:
        """Append formatted child edge lines recursively."""
        indent = INDENT_UNIT * depth
        for first_char in sorted(node.children):
            child_node = node.children[first_char]
            suffix_tag = "" if child_node.suffix_index is None else f" [{child_node.suffix_index}]"
            lines.append(f"{indent}|-- {child_node.edge_label}{suffix_tag}")
            self._append_tree_lines(child_node, depth + 1, lines)
