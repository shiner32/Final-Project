## Building the project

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
