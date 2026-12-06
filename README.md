## n-Queens Benchmarking
In an n-Queens problem, one needs to place n queens on an n by n chessboard such that no queen attacks any other queen.
In this project, we implement a version of the problem where a player picks a row for i'th queen to be placed in i'th column.
We benchmark several search algorithms and SAT solvers to assess the speed of finding a solution.

#### Building the project

- Install homebrew
```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

- Install uv
```
brew install uv
```

- Install a C++ compiler (needed for the C++ search extension). On macOS:
```
xcode-select --install
```
On Linux install `g++` (e.g. `sudo apt install build-essential`); on Windows install
"Desktop development with C++" from the Visual Studio Build Tools.

- Install the project (this also compiles the C++ extension)
```
uv sync
```

- Run the file with
```
uv run python [filename]
```

If you want to add dependencies, use
```
uv add [dependency]
```

To remove
```
uv remove [dependency]
```

#### C++ search algorithms

`src/final_project/search_cpp.py` provides C++ versions of the search algorithms in
`search.py`. They have the same names with a `Cpp` suffix, so both versions can be
used side by side:

| Python (`final_project.search`) | C++ (`final_project.search_cpp`) |
| --- | --- |
| `depthFirstSearch` | `depthFirstSearchCpp` |
| `breadthFirstSearch` | `breadthFirstSearchCpp` |
| `greedyBestFirstSearch` | `greedyBestFirstSearchCpp` |

```python
from final_project.problem import NQueensProblem
from final_project.search_cpp import greedyBestFirstSearchCpp

result = greedyBestFirstSearchCpp(NQueensProblem(n=20, legal_only=True))
print(result.actions, result.nodes_expanded)
result.draw_board()
```

The C++ code does exactly the same search as the Python code (same successor order,
heuristic values, dead-end pruning and tie-breaking), so both return the same solution
after expanding the same number of nodes. Differences: they return a `CppSearchResult`
(or `None`) instead of a `Node` (`result.actions` equals `getPath(node)`), and
`greedyBestFirstSearchCpp` accepts only the three heuristics from `search.py` (as the
function or as `"attacked_squares"`, `"attacked_queens"`, `"null"`), not arbitrary
Python callables.

Like Python, the C++ code frees search nodes as soon as nothing refers to them, so DFS
and GBFS use little memory. BFS is limited by memory rather than time: its frontier
holds every partial board of the current depth (n=14 needs about 0.6 GB, and each
larger n several times more).

Layout: `cpp/nqueens_search.{hpp,cpp}` is the plain C++ implementation,
`cpp/bindings.cpp` the CPython binding (module `final_project._search_cpp`), and
`setup.py` declares the extension for setuptools.

- Rebuild after editing the C++ sources: `uv sync` notices the change and recompiles.
If it ever doesn't, force it with
```
uv sync --reinstall-package final-project
```

- Check that C++ and Python agree (about half a minute):
```
uv run python tests/test_search_cpp.py
```

- Time Python against C++ on growing board sizes:
```
uv run python -m final_project.compare_cpp                  # GBFS, legal_only=True
uv run python -m final_project.compare_cpp --algo dfs --timeout 30
```

- Run the full benchmark (now includes the C++ versions):
```
uv run python src/final_project/main.py
```
