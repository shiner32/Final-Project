"""C++ versions of the search algorithms in final_project.search.

Same names with a ``Cpp`` suffix, so they don't clash with the Python ones.
They take the same NQueensProblem and run the same search, but return the
list of actions (what ``search.getPath(node)`` gives), or None if there is no
solution. greedyBestFirstSearchCpp supports the three heuristics defined in
search.py, passed as the function or by name.
"""

from final_project import _search_cpp
from final_project import search

_HEURISTIC_NAMES = {
    search.nullHeuristic: "null",
    search.attackedQueensHeuristic: "attacked_queens",
    search.attackedSquaresHeuristic: "attacked_squares",
}


def _run(algorithm, problem, heuristic="attacked_squares"):
    start = problem.getStartState()
    return _search_cpp.search(algorithm, start.n, start.queens, problem.legal_only, heuristic)


def depthFirstSearchCpp(problem):
    return _run("dfs", problem)


def breadthFirstSearchCpp(problem):
    return _run("bfs", problem)


def greedyBestFirstSearchCpp(problem, heuristic=search.attackedSquaresHeuristic):
    return _run("gbfs", problem, _HEURISTIC_NAMES.get(heuristic, heuristic))
