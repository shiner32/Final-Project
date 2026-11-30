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

- Install the project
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
