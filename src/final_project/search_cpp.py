"""C++ versions of the search algorithms in ``final_project.search``.

Each function takes the same ``NQueensProblem`` as its pure-Python counterpart
and carries a ``Cpp`` suffix, so both versions can be imported side by side::

    from final_project.search import greedyBestFirstSearch          # pure Python
    from final_project.search_cpp import greedyBestFirstSearchCpp   # C++

The C++ code reproduces the Python search step for step (same successor order,
heuristic values, dead-end pruning and tie-breaking), so for a given problem
both return the same solution after expanding the same number of nodes; only
the speed differs.

Differences from the Python functions:
  * They return a ``CppSearchResult`` (or ``None`` if no solution exists)
    instead of a ``Node``. ``result.actions`` equals ``getPath(node)``.
  * ``greedyBestFirstSearchCpp`` accepts one of the three heuristics defined in
    ``final_project.search`` (as the function or as its name), not an arbitrary
    Python callable, because the heuristic runs inside C++.
"""

from __future__ import annotations

from dataclasses import dataclass

from final_project import search as _py_search
from final_project.problem import BoardState, NQueensProblem

try:
    from final_project import _search_cpp
except ImportError as exc:  # pragma: no cover - depends on the build
    raise ImportError(
        "The C++ extension final_project._search_cpp is not built. "
        "From the project root run `uv sync` (or `uv sync --reinstall-package final-project` "
        "after editing the C++ sources). See README.md."
    ) from exc

__all__ = [
    "CppSearchResult",
    "depthFirstSearchCpp",
    "breadthFirstSearchCpp",
    "greedyBestFirstSearchCpp",
]

_HEURISTIC_NAMES = {
    _py_search.nullHeuristic: "null",
    _py_search.attackedQueensHeuristic: "attacked_queens",
    _py_search.attackedSquaresHeuristic: "attacked_squares",
}


@dataclass(frozen=True)
class CppSearchResult:
    """Outcome of a C++ search."""

    n: int
    queens: list[tuple[int, int]]   # final board as (row, col) pairs, like BoardState.queens
    actions: list[tuple[int, int]]  # moves from the start state, same as search.getPath(node)
    nodes_expanded: int             # number of getSuccessors() calls the search made
    nodes_generated: int            # successors pushed onto the frontier
    nodes_pruned: int               # GBFS successors skipped as dead ends (0 for DFS/BFS)
    max_frontier: int               # peak frontier size

    def to_board_state(self) -> BoardState:
        return BoardState(size=self.n, start_state=list(self.queens))

    def draw_board(self) -> None:
        self.to_board_state().draw_board()


def _run(algorithm: str, problem: NQueensProblem, heuristic: str = "attacked_squares") -> CppSearchResult | None:
    start = problem.getStartState()
    start_rows = [r for r, _ in start.queens]
    found, rows, expanded, generated, pruned, max_frontier = _search_cpp.search(
        algorithm, start.n, start_rows, bool(problem.legal_only), heuristic
    )
    if not found:
        return None
    queens = [(r, c) for c, r in enumerate(rows)]
    return CppSearchResult(
        n=start.n,
        queens=queens,
        actions=queens[len(start_rows):],
        nodes_expanded=expanded,
        nodes_generated=generated,
        nodes_pruned=pruned,
        max_frontier=max_frontier,
    )


def depthFirstSearchCpp(problem: NQueensProblem) -> CppSearchResult | None:
    """C++ equivalent of ``search.depthFirstSearch``."""
    return _run("dfs", problem)


def breadthFirstSearchCpp(problem: NQueensProblem) -> CppSearchResult | None:
    """C++ equivalent of ``search.breadthFirstSearch``."""
    return _run("bfs", problem)


def greedyBestFirstSearchCpp(problem: NQueensProblem, heuristic="attacked_squares") -> CppSearchResult | None:
    """C++ equivalent of ``search.greedyBestFirstSearch``.

    ``heuristic`` may be ``"attacked_squares"`` (default, same as the Python
    default), ``"attacked_queens"``, ``"null"``, or the matching function from
    ``final_project.search``.
    """
    if callable(heuristic):
        try:
            heuristic = _HEURISTIC_NAMES[heuristic]
        except KeyError:
            raise TypeError(
                "greedyBestFirstSearchCpp only supports the heuristics defined in final_project.search "
                "(nullHeuristic, attackedQueensHeuristic, attackedSquaresHeuristic)"
            ) from None
    return _run("gbfs", problem, heuristic)
