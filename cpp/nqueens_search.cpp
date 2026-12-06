#include "nqueens_search.hpp"

#include <cstdlib>
#include <deque>
#include <initializer_list>
#include <queue>
#include <stdexcept>
#include <string>

namespace nqueens {
namespace {

// A node waiting in the frontier. The board itself is not stored: it is rebuilt
// from the parent chain when the node is popped (O(n), the same cost as the
// board copy Python makes for every successor, but without allocating one).
struct Node {
    std::int64_t parent;      // slot of the parent in the Arena, -1 for the start node
    std::int64_t collisions;  // BoardState.count_collisions() of this node's board
    std::int32_t row;         // row of the queen this node's action placed (-1 for start)
    std::int32_t depth;       // number of queens on the board
};

// Expanded nodes that still have descendants alive, with reference counts.
// Python frees a Node as soon as nothing points to it; this does the same, so
// memory stays proportional to the frontier (plus its ancestors) instead of
// growing with every expansion.
class Arena {
public:
    struct Slot {
        std::int64_t parent;
        std::int32_t row;
        std::int32_t depth;
        std::uint32_t refs;  // children alive in the frontier or in the arena
    };

    std::int64_t alloc(const Node& node) {
        const Slot slot{node.parent, node.row, node.depth, 0};
        if (!free_.empty()) {
            const std::int64_t index = free_.back();
            free_.pop_back();
            slots_[static_cast<std::size_t>(index)] = slot;
            return index;
        }
        slots_.push_back(slot);
        return static_cast<std::int64_t>(slots_.size() - 1);
    }

    void add_ref(std::int64_t index) { ++slots_[static_cast<std::size_t>(index)].refs; }
    std::uint32_t refs(std::int64_t index) const { return slots_[static_cast<std::size_t>(index)].refs; }
    const Slot& operator[](std::int64_t index) const { return slots_[static_cast<std::size_t>(index)]; }

    // Frees a slot with no children and releases its hold on its parent,
    // cascading up the chain of ancestors that end up with no children either.
    void release(std::int64_t index) {
        while (index >= 0) {
            Slot& slot = slots_[static_cast<std::size_t>(index)];
            const std::int64_t parent = slot.parent;
            free_.push_back(index);
            if (parent < 0) return;
            if (--slots_[static_cast<std::size_t>(parent)].refs > 0) return;
            index = parent;
        }
    }

private:
    std::vector<Slot> slots_;
    std::vector<std::int64_t> free_;
};

constexpr double kNoFreeSquares = 1e15;                    // value used by attackedSquaresHeuristic
constexpr std::uint64_t kCancelPollMask = (1u << 13) - 1;  // poll every 8192 pops

// Rebuilds boards and generates successors, reproducing
// NQueensProblem.getActions / getSuccessors, BoardState.count_attacked and the
// heuristics exactly. Per-column bookkeeping (row counts and diagonal counts)
// replaces the pairwise is_attacked() loops, so the *values* are identical but
// cheaper to get.
class Expander {
public:
    Expander(int n, const std::vector<int>& start, bool legal_only, Algorithm algo, Heuristic h)
        : n_(n), start_(start), start_depth_(static_cast<int>(start.size())), legal_only_(legal_only),
          algo_(algo), h_(h), rows_(static_cast<std::size_t>(n)), row_count_(static_cast<std::size_t>(n), 0),
          diag1_(static_cast<std::size_t>(2 * n - 1), 0), diag2_(static_cast<std::size_t>(2 * n - 1), 0),
          next_col_attacked_(static_cast<std::size_t>(n), 0) {}

    const std::vector<int>& rows() const { return rows_; }
    std::uint64_t pruned() const { return pruned_; }

    bool is_goal(const Node& node) const { return node.depth == n_ && node.collisions == 0; }

    // Fills rows_[0 .. node.depth) with the node's board.
    void rebuild(const Node& node, const Arena& arena) {
        for (int c = 0; c < start_depth_; ++c) rows_[c] = start_[c];
        if (node.depth > start_depth_) rows_[node.depth - 1] = node.row;
        for (std::int64_t p = node.parent; p >= 0; p = arena[p].parent) {
            const Arena::Slot& slot = arena[p];
            if (slot.depth > start_depth_) rows_[slot.depth - 1] = slot.row;
        }
    }

    // Priority of the start state: heuristic(s0).
    double start_priority(const Node& start) {
        if (algo_ != Algorithm::GBFS) return 0.0;
        for (int c = 0; c < start_depth_; ++c) rows_[c] = start_[c];
        // count_attacked() on the start board, from scratch.
        int attacked = 0;
        const int c = start_depth_;
        if (start_depth_ > 0 && c < n_) {
            for (int r = 0; r < n_; ++r) {
                for (int qc = 0; qc < c; ++qc) {
                    const int qr = rows_[qc];
                    if (qr == r || std::abs(qr - r) == c - qc) { ++attacked; break; }
                }
            }
        }
        return heuristic(start, attacked);
    }

    // Calls emit(child, priority) for every successor that the Python search
    // pushes, in the same order. The node's board must already be in rows_.
    template <class Emit>
    void expand(const Node& node, Emit&& emit) {
        const int k = node.depth;
        if (k >= n_) return;  // getActions returns [] on a full board
        const int c = k;      // next free column

        for (int col = 0; col < k; ++col) {
            const int r = rows_[col];
            ++row_count_[r];
            ++diag1_[r - col + n_ - 1];
            ++diag2_[r + col];
        }

        // GBFS needs every child's count_attacked(), i.e. the attacked squares of
        // column c+1. Those attacked by the *existing* queens are shared by all
        // children; each child only adds its new queen, so precompute the shared part.
        const bool gbfs = algo_ == Algorithm::GBFS;
        const bool child_full = k + 1 == n_;
        int shared_attacked = 0;
        if (gbfs && !child_full) {
            for (int r = 0; r < n_; ++r) {
                const bool hit = row_count_[r] > 0 || diag1_[r - (c + 1) + n_ - 1] > 0 || diag2_[r + c + 1] > 0;
                next_col_attacked_[r] = hit;
                shared_attacked += hit;
            }
        }

        for (int r = 0; r < n_; ++r) {
            // Queens attacking (r, c): same row or same diagonal (columns all differ).
            const int attackers = row_count_[r] + diag1_[r - c + n_ - 1] + diag2_[r + c];
            if (legal_only_ && attackers > 0) continue;
            const Node child{node.parent /* set by caller */, node.collisions + attackers, r, k + 1};

            double priority = 0.0;
            if (gbfs) {
                // child.count_attacked(): 0 on a full board, otherwise the shared
                // squares plus those the new queen at (r, c) hits in column c+1.
                int attacked = 0;
                if (!child_full) {
                    attacked = shared_attacked;
                    for (int r2 : {r - 1, r, r + 1}) {
                        if (r2 >= 0 && r2 < n_ && !next_col_attacked_[r2]) ++attacked;
                    }
                    if (attacked == n_) {  // dead end: no free square in the next column
                        ++pruned_;
                        continue;
                    }
                }
                priority = heuristic(child, attacked);
            }
            emit(child, priority);
        }

        for (int col = 0; col < k; ++col) {
            const int r = rows_[col];
            row_count_[r] = 0;
            diag1_[r - col + n_ - 1] = 0;
            diag2_[r + col] = 0;
        }
    }

private:
    double heuristic(const Node& state, int attacked) const {
        switch (h_) {
            case Heuristic::Null:
                return 0.0;
            case Heuristic::AttackedQueens:
                return static_cast<double>(state.collisions);
            case Heuristic::AttackedSquares:
            default:
                if (attacked == n_) return kNoFreeSquares;
                return static_cast<double>(attacked) +
                       static_cast<double>(n_) * static_cast<double>(n_ - state.depth);
        }
    }

    int n_;
    const std::vector<int>& start_;
    int start_depth_;
    bool legal_only_;
    Algorithm algo_;
    Heuristic h_;
    std::vector<int> rows_;
    std::vector<int> row_count_;
    std::vector<int> diag1_;  // index r - c + n - 1
    std::vector<int> diag2_;  // index r + c
    std::vector<char> next_col_attacked_;
    std::uint64_t pruned_ = 0;
};

std::int64_t count_collisions(const std::vector<int>& rows) {
    std::int64_t count = 0;
    for (std::size_t i = 0; i < rows.size(); ++i) {
        for (std::size_t j = i + 1; j < rows.size(); ++j) {
            const long dr = std::labs(static_cast<long>(rows[i]) - rows[j]);
            if (dr == 0 || dr == static_cast<long>(j - i)) ++count;
        }
    }
    return count;
}

// Frontier adapters so a single loop serves every algorithm.
struct StackFrontier {  // util.Stack
    std::vector<Node> items;
    void push(const Node& node, double) { items.push_back(node); }
    Node pop() { Node node = items.back(); items.pop_back(); return node; }
    bool empty() const { return items.empty(); }
    std::size_t size() const { return items.size(); }
};

struct QueueFrontier {  // util.Queue
    std::deque<Node> items;
    void push(const Node& node, double) { items.push_back(node); }
    Node pop() { Node node = items.front(); items.pop_front(); return node; }
    bool empty() const { return items.empty(); }
    std::size_t size() const { return items.size(); }
};

struct PriorityFrontier {  // util.PriorityQueue: heap of (priority, insertion count, item)
    struct Entry {
        double priority;
        std::uint64_t count;
        Node node;
    };
    struct Later {
        bool operator()(const Entry& a, const Entry& b) const {
            if (a.priority != b.priority) return a.priority > b.priority;
            return a.count > b.count;
        }
    };
    std::priority_queue<Entry, std::vector<Entry>, Later> heap;
    std::uint64_t counter = 0;
    void push(const Node& node, double priority) { heap.push(Entry{priority, counter++, node}); }
    Node pop() { Node node = heap.top().node; heap.pop(); return node; }
    bool empty() const { return heap.empty(); }
    std::size_t size() const { return heap.size(); }
};

template <class Frontier>
SearchResult run(Frontier& frontier, Expander& expander, const Node& start, const CancelFn& cancel) {
    SearchResult result;
    Arena arena;
    frontier.push(start, expander.start_priority(start));
    result.max_frontier = 1;
    std::uint64_t pops = 0;

    while (!frontier.empty()) {
        if ((++pops & kCancelPollMask) == 0 && cancel && cancel()) {
            result.cancelled = true;
            break;
        }
        const Node node = frontier.pop();
        expander.rebuild(node, arena);
        if (expander.is_goal(node)) {
            result.found = true;
            result.rows = expander.rows();
            break;
        }
        const std::int64_t slot = arena.alloc(node);
        ++result.expanded;
        expander.expand(node, [&](Node child, double priority) {
            child.parent = slot;
            frontier.push(child, priority);
            arena.add_ref(slot);
            ++result.generated;
        });
        if (arena.refs(slot) == 0) arena.release(slot);  // no children: drop it (and dead ancestors)
        if (frontier.size() > result.max_frontier) result.max_frontier = frontier.size();
    }
    result.pruned = expander.pruned();
    return result;
}

}  // namespace

SearchResult search(int n, const std::vector<int>& start_rows, bool legal_only,
                    Algorithm algorithm, Heuristic heuristic, const CancelFn& cancel) {
    if (n < 1) throw std::invalid_argument("n must be positive");
    if (start_rows.size() > static_cast<std::size_t>(n))
        throw std::invalid_argument("start state has more queens than columns");
    for (int r : start_rows) {
        if (r < 0 || r >= n)
            throw std::invalid_argument("start state has a queen outside the board (row " + std::to_string(r) + ")");
    }

    Expander expander(n, start_rows, legal_only, algorithm, heuristic);
    const Node start{-1, count_collisions(start_rows), -1, static_cast<std::int32_t>(start_rows.size())};

    switch (algorithm) {
        case Algorithm::DFS: {
            StackFrontier f;
            return run(f, expander, start, cancel);
        }
        case Algorithm::BFS: {
            QueueFrontier f;
            return run(f, expander, start, cancel);
        }
        case Algorithm::GBFS:
        default: {
            PriorityFrontier f;
            return run(f, expander, start, cancel);
        }
    }
}

}  // namespace nqueens
