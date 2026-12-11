# BonusLab — Variant 4: Suffix Tree & Depth-First Search (DFS)

Minimal, dependency-free Python implementations of a **Suffix Tree** and **Depth-First Search (DFS)** with a separated interactive CLI, unit tests (>90% coverage), and console build support via `uv`.

---

## Project Structure

```text
BonusLab/
├── pyproject.toml
├── README.md
├── src/
│   └── bonus_lab/
│       ├── __init__.py
│       ├── __main__.py
│       ├── suffix_tree.py   # Domain: compressed Suffix Tree
│       ├── dfs.py           # Domain: Graph & DFS traversal / path finding
│       └── cli.py           # Separated console menu interface
└── tests/
    ├── test_suffix_tree.py
    ├── test_dfs.py
    └── test_cli.py
```

---

## Setup, Run, Test & Build (Console)

### 1. Install dev environment (`uv`)

```bash
uv sync
```

### 2. Run the interactive CLI

```bash
uv run bonus-lab
# or
uv run python -m bonus_lab
```

### 3. Run unit tests with coverage (>90%)

```bash
uv run pytest --cov=bonus_lab --cov-report=term-missing
```

### 4. Run linter (`ruff`)

```bash
uv run ruff check .
```

### 5. Build packages & standalone runnable artifact

Build wheel and source distribution:

```bash
uv build
```

Build a zero-dependency standalone executable archive (`.pyz`) and run it independently of `.venv`:

```bash
python3 -m zipapp src -m "bonus_lab.cli:main" -o dist/bonus_lab.pyz
python3 dist/bonus_lab.pyz
```

---

## Variant 4 Theory & Defense Notes

### Part A — Data Structure: Suffix Tree

#### 1. Step-by-Step Algorithm Description

1. **Append sentinel**: Given a non-empty string $S$ (not containing `$`), append the unique terminal symbol `$` to get $T = S + \text{"\$"}$ of length $n$. Because `$` appears nowhere else, no suffix can be a prefix of another suffix.
2. **Initialize root**: Create an empty `root` node whose `children` map maps the first character of an outgoing edge to a child node.
3. **Insert suffixes one by one**: For each starting index $i = 0, 1, \dots, n - 1$, insert `remaining_suffix = T[i:]` starting from `current_node = root`:
   - Look up `first_char = remaining_suffix[0]` in `current_node.children`.
   - **Case 1 (No matching edge)**: Create a new leaf node with `edge_label = remaining_suffix` and `suffix_index = i`, and attach it under `first_char`.
   - **Case 2 (Matching edge exists)**: Let `child_node` be the child for `first_char`. Compute `prefix_length`, the length of the longest common prefix between `remaining_suffix` and `child_node.edge_label`.
     - **Case 2a (Partial match: `prefix_length < len(child_node.edge_label)`)**: Split `child_node`'s incoming edge at `prefix_length` into:
       1. A new internal `split_node` with `edge_label = child_node.edge_label[:prefix_length]`.
       2. The existing `child_node` updated to `edge_label = child_node.edge_label[prefix_length:]`.
       3. A new leaf with `edge_label = remaining_suffix[prefix_length:]` and `suffix_index = i`.
     - **Case 2b (Full edge match: `prefix_length == len(child_node.edge_label)`)**: Advance `current_node = child_node`, slice `remaining_suffix = remaining_suffix[prefix_length:]`, and repeat.
4. **Substring search (`find_all(pattern)`)**: Walk from `root` along edges matching `pattern`. If a mismatch occurs or an edge is missing, return `[]`. If all characters of `pattern` match at some node $v$, collect all `suffix_index` values from leaves in the subtree of $v$ and return them sorted.

---

#### 2. Concrete Execution Trace (`S = "aba"`, `T = "aba$"`)

Suffixes to insert:
- `i = 0`: `"aba$"`
- `i = 1`: `"ba$"`
- `i = 2`: `"a$"`
- `i = 3`: `"$"`

| Step | Inserted suffix | Action | Tree state (`parent --label--> child [suffix_index]`) |
| --- | --- | --- | --- |
| Init | — | Create empty root | `root` |
| `i = 0` | `"aba$"` | `'a'` not in `root.children` -> add leaf | `root --"aba$"--> leaf[0]` |
| `i = 1` | `"ba$"` | `'b'` not in `root.children` -> add leaf | `root --"aba$"--> leaf[0]`, `root --"ba$"--> leaf[1]` |
| `i = 2` | `"a$"` | `'a'` matches `"aba$"`; LCP(`"a$"`, `"aba$"`) = `1 < 3` -> split edge at index `1` | `root --"a"--> N1`; `N1 --"ba$"--> leaf[0]`, `N1 --"$"--> leaf[2]`; `root --"ba$"--> leaf[1]` |
| `i = 3` | `"$"` | `'$'` not in `root.children` -> add leaf | `root --"$"--> leaf[3]`, `root --"a"--> N1 (-- "ba$"--> leaf[0], --"$"--> leaf[2])`, `root --"ba$"--> leaf[1]` |

**Search trace for `pattern = "a"`:**
1. At `root`, look up `'a'` -> edge `"a"` to internal node `N1`.
2. LCP(`"a"`, `"a"`) = `1 == len("a")` -> match ends at `N1`.
3. Traverse subtree of `N1`: collect leaf indices `0` (`"ba$"` leaf) and `2` (`"$"` leaf).
4. Sort and return `[0, 2]` (indeed `"aba"` has `'a'` at indices `0` and `2`).

---

#### 3. Time and Space Complexity

Let $n = |S| + 1$ be the length of the indexed string with `$`, $m = |P|$ be the pattern length, and $k$ be the number of occurrences.

- **Construction time: $O(n^2)$**
  There are $n$ suffixes inserted sequentially. Inserting suffix $i$ walks at most $n - i$ characters down the tree using $O(1)$ dictionary lookups per node and at most one edge split, taking $O(n)$ time per suffix and $\sum_{i=0}^{n-1} O(n - i) = O(n^2)$ total. *(Note: Ukkonen's algorithm achieves $O(n)$ build time, intentionally omitted here for simplicity.)*
- **Search (`contains`) time: $O(m)$**
  Each character of `pattern` is compared at most once along a single root-downward path, with $O(1)$ average-case dictionary lookup per node.
- **Search (`find_all`) time: $O(m + k \log k)$**
  $O(m)$ to locate the subtree node, $O(k)$ to visit the subtree (which has $k$ leaves and $< k$ internal nodes), plus $O(k \log k)$ to sort the indices.
- **Space: $O(n)$ nodes/edges, $O(n^2)$ label characters**
  The tree has exactly $n$ leaves and at most $n - 1$ internal nodes (since every internal node has $\ge 2$ children), so $O(n)$ nodes/edges. Storing explicit string slices on `edge_label` takes $O(n^2)$ characters in the worst case (e.g., all distinct characters).

---

#### 4. Invariants and Preservation

1. **Unique First-Character Branching Invariant**: For every node, all outgoing edges start with distinct first characters (`children` keys are unique).
   - *Preserved*: A new child is added under `first_char` only when `first_char not in current_node.children`. During `_split_edge`, `split_index` is the first position where `child_node.edge_label` and `remaining_suffix` differ, so `old_suffix_part[0] != new_suffix_part[0]`.
2. **Compressed Internal Node Invariant**: Every non-root internal node has at least 2 children.
   - *Preserved*: Internal nodes are created exclusively by `_split_edge`, which always attaches two distinct children (`child_node` and the new leaf), and edges are never removed.
3. **Prefix-Free Suffix / One-to-One Leaf Invariant**: Every suffix $T[i..n]$ corresponds to a unique leaf with `suffix_index = i`, and no suffix is a prefix of another.
   - *Preserved*: Constructor validates that `$` is absent from `text` and appends a single `$` at the end. Thus any two distinct suffixes must differ at or before the shorter one's `$`, ensuring a valid split point always exists.
4. **Path-Concatenation Invariant**: Concatenating `edge_label` strings along the path from `root` to the leaf with `suffix_index = i` equals `T[i:]`.
   - *Preserved*: When `_split_edge` splits `edge_label` into `shared_prefix + old_suffix_part`, the path to `child_node` (and all its descendants) keeps the exact same concatenated string, while the new leaf gets `shared_prefix + new_suffix_part == remaining_suffix`.

---

### Part B — Algorithm: Depth-First Search (DFS)

#### 1. Step-by-Step Algorithm Description

Given a graph $G = (V, E)$ (represented as an adjacency list) and a `start_vertex`:

1. Initialize an empty set `visited`, an empty list `visit_order`, and an explicit LIFO `stack = [start_vertex]`.
2. While `stack` is not empty:
   - Pop `current_vertex` from the top of `stack`.
   - If `current_vertex` is already in `visited`, skip it and continue.
   - Mark `current_vertex` as visited (`visited.add(current_vertex)`) and append it to `visit_order`.
   - Iterate through `neighbors(current_vertex)` in **reverse** order and push each neighbor not yet in `visited` onto `stack` (so the leftmost neighbor sits on top of the stack and is explored first, matching recursive DFS).
3. When `stack` becomes empty, return `visit_order`.

---

#### 2. Concrete Numeric Example (Execution Trace)

Consider an undirected graph with vertices $\{1, 2, 3, 4, 5\}$ and edges $(1, 2), (1, 3), (2, 4), (2, 5), (4, 1)$:

Adjacency lists (in edge insertion order):
- `1`: `[2, 3, 4]`
- `2`: `[1, 4, 5]`
- `3`: `[1]`
- `4`: `[2, 1]`
- `5`: `[2]`

Let's trace `depth_first_search(graph, "1")`:

| Step | Popped | Visited before pop? | Pushed (reversed unvisited) | `visited` after step | `stack` (bottom -> top) | `visit_order` |
| --- | --- | --- | --- | --- | --- | --- |
| Init | — | — | — | `{}` | `[1]` | `[]` |
| 1 | `1` | No | `4, 3, 2` | `{1}` | `[4, 3, 2]` | `[1]` |
| 2 | `2` | No | `5, 4` | `{1, 2}` | `[4, 3, 5, 4]` | `[1, 2]` |
| 3 | `4` | No | *(none unvisited)* | `{1, 2, 4}` | `[4, 3, 5]` | `[1, 2, 4]` |
| 4 | `5` | No | *(none unvisited)* | `{1, 2, 4, 5}` | `[4, 3]` | `[1, 2, 4, 5]` |
| 5 | `3` | No | *(none unvisited)* | `{1, 2, 4, 5, 3}` | `[4]` | `[1, 2, 4, 5, 3]` |
| 6 | `4` | **Yes (skip)** | — | `{1, 2, 4, 5, 3}` | `[]` | `[1, 2, 4, 5, 3]` |

Result: `['1', '2', '4', '5', '3']`. Notice Step 6 shows why checking `if current_vertex in visited: continue` prevents revisiting vertices pushed earlier along another edge.

---

#### 3. Time and Space Complexity

Let $V$ be the number of vertices and $E$ be the number of edges in the graph.

- **Time Complexity: $O(V + E)$**
  Every vertex enters `visited` and is expanded at most once ($O(V)$). During expansion of a vertex $u$, we scan its adjacency list once; across the whole traversal each directed edge is examined once and each undirected edge is examined at most twice ($O(E)$). Set membership checks take $O(1)$ average time.
- **Space Complexity: $O(V + E)$ (or $O(V)$ auxiliary for `visited` and `visit_order`)**
  `visited` and `visit_order` each store at most $V$ vertices ($O(V)$). In iterative DFS without an extra "in-stack" set, a vertex can be pushed onto `stack` up to its degree times, so `stack` size is bounded by $O(V + E)$ (whereas recursive DFS uses $O(V)$ call-stack space).
