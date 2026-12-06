// C++ port of the search algorithms in src/final_project/search.py, specialised
// to NQueensProblem from src/final_project/problem.py.
//
// The port is *behaviour-identical* to the Python code: same successor order,
// same heuristic values, same dead-end pruning and the same priority-queue
// tie-breaking (FIFO on equal priority, like util.PriorityQueue). Given the same
// problem it returns the same solution after expanding the same number of nodes.
// Only the speed differs. This header has no Python dependency.
#pragma once

#include <cstdint>
#include <functional>
#include <vector>

namespace nqueens {

enum class Algorithm {
    DFS,   // depthFirstSearch
    BFS,   // breadthFirstSearch
    GBFS,  // greedyBestFirstSearch
};

// Mirrors the heuristics in search.py (used by GBFS only).
enum class Heuristic {
    Null,             // nullHeuristic
    AttackedQueens,   // attackedQueensHeuristic  (state.count_collisions())
    AttackedSquares,  // attackedSquaresHeuristic (count_attacked() + n*(n-k), 1e15 if no free square)
};

struct SearchResult {
    bool found = false;
    bool cancelled = false;
    std::vector<int> rows;           // rows[c] = row of the queen in column c
    std::uint64_t expanded = 0;      // calls to the equivalent of getSuccessors()
    std::uint64_t generated = 0;     // nodes pushed onto the frontier (excl. start)
    std::uint64_t pruned = 0;        // GBFS successors skipped as dead ends
    std::uint64_t max_frontier = 0;  // peak frontier size
};

// Polled every few thousand expansions; return true to abort the search.
using CancelFn = std::function<bool()>;

// n          board size (BoardState.n)
// start_rows rows of the queens already placed in columns 0..k-1
// legal_only NQueensProblem.legal_only
// heuristic  only used by GBFS
SearchResult search(int n, const std::vector<int>& start_rows, bool legal_only,
                    Algorithm algorithm, Heuristic heuristic = Heuristic::AttackedSquares,
                    const CancelFn& cancel = {});

}  // namespace nqueens
