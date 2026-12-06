# Lab 4 — Generic Programming (Variant 1)

## Implemented Components

- **Task 1 (Sorting — Variant 1)** in `sorting/`:
  - Generic in-place `bubble_sort` and `bubble_sorted` (`MutableSequence[T]` / `Iterable[T]`)
  - Generic `patience_sort`, `patience_sort_inplace`, and `deal_into_piles`
  - Sample user-defined class `Asset` with `order=True` and custom `key` sorting
- **Task 2 (Undirected Graph, Adjacency Matrix — Variant 2.1.1)** in `graph/`:
  - Generic `UndirectedGraph(Generic[V])` with encapsulated adjacency matrix
  - Default/copy/clone/`assign_from` constructors, `__del__`, `is_empty`, `clear`, comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`)
  - Vertex/edge addition, removal, existence checks, vertex/edge counts, vertex/edge degrees, custom exceptions
  - Bidirectional forward/reverse and mutable/const iterators (vertices, edges, incident edges, adjacent vertices) with iterator-based removal
  - Generic algorithms (`for_each`, `find_if`, `count_if`, `collect`) and iterator-based `__str__`
- **Console Interface** in `cli/` and `__main__.py`

## Running from Console

```bash
python3 -m cli
# or
python3 __main__.py
```

## Testing, Linting, and Coverage

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
uv run --with coverage coverage run -m pytest
uv run --with coverage coverage report --fail-under=91
```

## Building Console & Release Artifacts

Build wheel and source distribution:
```bash
uv build
```

Build standalone runnable release artifact (`lab4-generics.pyz`, runs with Python 3.11+ without installing dependencies):
```bash
mkdir -p build/stage dist
cp -r sorting graph cli __main__.py build/stage/
python3 -m zipapp build/stage -p "/usr/bin/env python3" -o dist/lab4-generics.pyz
python3 dist/lab4-generics.pyz
```

## GitHub Actions CI/CD Workflow

Place the following workflow at `.github/workflows/Lab4-CI.yml` in the repository root:

```yaml
name: Lab4 CI

on:
  push:
    branches: [main, Lab4]
    tags: ["lab4-v*"]
  pull_request:

permissions:
  contents: write

defaults:
  run:
    working-directory: Lab4

jobs:
  checks:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
        with:
          enable-cache: true
          python-version: ${{ matrix.python-version }}
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run --with coverage coverage run -m pytest
      - run: uv run --with coverage coverage report --fail-under=91

  release:
    needs: checks
    runs-on: ubuntu-latest
    if: startsWith(github.ref, 'refs/tags/lab4-v') || github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
        with:
          python-version: "3.13"
      - run: uv build
      - name: Build standalone zipapp
        run: |
          mkdir -p build/stage
          cp -r sorting graph cli __main__.py build/stage/
          python3 -m zipapp build/stage -p "/usr/bin/env python3" -o dist/lab4-generics.pyz
      - uses: softprops/action-gh-release@v2
        if: startsWith(github.ref, 'refs/tags/lab4-v')
        with:
          files: |
            Lab4/dist/*.whl
            Lab4/dist/*.tar.gz
            Lab4/dist/lab4-generics.pyz
```
