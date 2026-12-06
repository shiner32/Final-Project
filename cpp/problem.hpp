// C++ version of src/final_project/problem.py
#pragma once

#include <algorithm>
#include <cstdlib>
#include <stdexcept>
#include <tuple>
#include <utility>
#include <vector>

using Queen = std::pair<int, int>;  // (r, c)

class BoardState {
public:
    int n;
    std::vector<Queen> queens;
    int curr_col;

    explicit BoardState(int size = 4, std::vector<Queen> start_state = {}) : n(size) {
        // Note: (0,0) places queen to top left corner of the board
        if (static_cast<int>(start_state.size()) > n)
            throw std::invalid_argument("Error: Invalid start state given.");
        // checking no gaps and finding curr_col
        std::stable_sort(start_state.begin(), start_state.end(),
                         [](const Queen& a, const Queen& b) { return a.second < b.second; });
        for (int idx = 0; idx < static_cast<int>(start_state.size()); ++idx) {
            if (start_state[idx].second != idx)
                throw std::invalid_argument("Error: Invalid start state given.");
        }
        queens = std::move(start_state);
        curr_col = static_cast<int>(queens.size());
    }

    int count_attacked() const {
        int c = curr_col;
        if (queens.empty() || c == n) return 0;
        int count = 0;
        for (int r = 0; r < n; ++r) {
            for (const Queen& q : queens) {
                if (is_attacked(q, {r, c})) {
                    ++count;
                    break;
                }
            }
        }
        return count;
    }

    static bool is_attacked(const Queen& q1, const Queen& q2) {
        auto [r1, c1] = q1;
        auto [r2, c2] = q2;
        return r1 == r2 || c1 == c2 || std::abs(r1 - r2) == std::abs(c1 - c2);
    }

    void place_queen(const Queen& q) {
        if (q.second != curr_col)
            throw std::invalid_argument("Error: Queen must be placed in the next free column.");
        queens.push_back(q);
        curr_col += 1;
    }

    int count_collisions() const {
        int count = 0;
        for (size_t idx = 0; idx < queens.size(); ++idx) {
            for (size_t j = idx + 1; j < queens.size(); ++j) {
                if (is_attacked(queens[idx], queens[j])) ++count;
            }
        }
        return count;
    }
};

using Successor = std::tuple<BoardState, Queen, int>;  // (state, action, cost)

class NQueensProblem {
public:
    BoardState start;
    bool legal_only;

    NQueensProblem(int n, const BoardState* start_state = nullptr, bool legal_only_ = false)
        : start(start_state ? *start_state : BoardState(n)), legal_only(legal_only_) {
        if (n < 4) throw std::invalid_argument("n must be at least 4");
    }

    bool isGoalState(const BoardState& state) const {
        return static_cast<int>(state.queens.size()) == state.n && state.count_collisions() == 0;
    }

    const BoardState& getStartState() const { return start; }

    std::vector<Queen> getActions(const BoardState& state) const {
        std::vector<Queen> actions;
        if (static_cast<int>(state.queens.size()) >= state.n) return actions;
        int c = state.curr_col;
        for (int r = 0; r < state.n; ++r) {
            if (legal_only) {
                // add action if not attacked by any queen
                bool attacked = false;
                for (const Queen& q : state.queens) {
                    if (BoardState::is_attacked(q, {r, c})) {
                        attacked = true;
                        break;
                    }
                }
                if (attacked) continue;
            }
            actions.push_back({r, c});
        }
        return actions;
    }

    std::vector<Successor> getSuccessors(const BoardState& state) const {
        std::vector<Successor> successors;
        for (const Queen& a : getActions(state)) {
            BoardState suc(state.n, state.queens);
            suc.place_queen(a);
            successors.emplace_back(std::move(suc), a, 1);
        }
        return successors;
    }
};
