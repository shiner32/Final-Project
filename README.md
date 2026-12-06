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

`cpp/` contains a C++ version of the search code that mirrors the Python files:
`problem.hpp` ↔ `problem.py`, `util.hpp` ↔ `util.py` (Stack, Queue, PriorityQueue),
`search.hpp` ↔ `search.py`. `bindings.cpp` makes it importable from Python, and
`src/final_project/search_cpp.py` is the Python API:

| Python (`final_project.search`) | C++ (`final_project.search_cpp`) |
| --- | --- |
| `depthFirstSearch` | `depthFirstSearchCpp` |
| `breadthFirstSearch` | `breadthFirstSearchCpp` |
| `greedyBestFirstSearch` | `greedyBestFirstSearchCpp` |

They take the same `NQueensProblem` and return the list of actions (the same as
`getPath(node)`), or `None` if there is no solution.

```python
from final_project.problem import NQueensProblem
from final_project.search_cpp import greedyBestFirstSearchCpp

print(greedyBestFirstSearchCpp(NQueensProblem(n=20, legal_only=True)))
```

`main.py` benchmarks the C++ versions alongside the Python ones:
```
uv run python src/final_project/main.py
```

After editing the C++ files, `uv sync` recompiles them. If it ever doesn't, run
`uv sync --reinstall-package final-project`.
