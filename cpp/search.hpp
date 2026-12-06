// C++ version of src/final_project/search.py
#pragma once

#include <algorithm>
#include <memory>
#include <optional>
#include <vector>

#include "problem.hpp"
#include "util.hpp"

struct Node;
using NodePtr = std::shared_ptr<Node>;  // like a Python reference: freed when nothing points to it

struct Node {
    BoardState state;
    std::optional<Queen> action;  // none for the start node
    NodePtr parent;
    double pathCost = 0;
};

inline std::vector<Queen> getPath(const NodePtr& node) {
    // Converts the result node from search algorithm into a list of actions
    std::vector<Queen> actions;
    for (Node* tracker = node.get(); tracker != nullptr; tracker = tracker->parent.get()) {
        if (tracker->action) actions.push_back(*tracker->action);
    }
    std::reverse(actions.begin(), actions.end());  // reverse as we start from finish node
    return actions;
}

inline NodePtr depthFirstSearch(const NQueensProblem& problem) {
    Stack<NodePtr> frontier;
    frontier.push(std::make_shared<Node>(Node{problem.getStartState(), std::nullopt, nullptr}));
    while (!frontier.isEmpty()) {
        NodePtr node = frontier.pop();
        if (problem.isGoalState(node->state)) return node;
        for (auto& [s1, action, cost] : problem.getSuccessors(node->state)) {
            frontier.push(std::make_shared<Node>(Node{std::move(s1), action, node}));
        }
    }
    return nullptr;
}

inline NodePtr breadthFirstSearch(const NQueensProblem& problem) {
    Queue<NodePtr> frontier;
    frontier.push(std::make_shared<Node>(Node{problem.getStartState(), std::nullopt, nullptr}));
    while (!frontier.isEmpty()) {
        NodePtr node = frontier.pop();
        if (problem.isGoalState(node->state)) return node;
        for (auto& [s1, action, cost] : problem.getSuccessors(node->state)) {
            frontier.push(std::make_shared<Node>(Node{std::move(s1), action, node}));
        }
    }
    return nullptr;
}

using Heuristic = double (*)(const BoardState& state);

inline double nullHeuristic(const BoardState&) { return 0; }

inline double attackedQueensHeuristic(const BoardState& state) {
    // Prefer lower number of queens under attack.
    return state.count_collisions();
}

inline double attackedSquaresHeuristic(const BoardState& state) {
    // Prefer lower number of attacked squares at greater depth,
    // returns infinity if there are no legal actions.
    int num_attacked = state.count_attacked();
    int k = static_cast<int>(state.queens.size());
    int n = state.n;
    if (num_attacked == state.n) return 1e15;  // no free squares
    return num_attacked + n * (n - k);
}

inline NodePtr greedyBestFirstSearch(const NQueensProblem& problem, Heuristic heuristic = attackedSquaresHeuristic) {
    PriorityQueue<NodePtr> frontier;
    const BoardState& s0 = problem.getStartState();
    frontier.push(std::make_shared<Node>(Node{s0, std::nullopt, nullptr}), heuristic(s0));
    while (!frontier.isEmpty()) {
        NodePtr node = frontier.pop();
        if (problem.isGoalState(node->state)) return node;
        for (auto& [s1, action, cost] : problem.getSuccessors(node->state)) {
            if (static_cast<int>(s1.queens.size()) < s1.n && s1.count_attacked() == s1.n) continue;
            double h = heuristic(s1);
            frontier.push(std::make_shared<Node>(Node{std::move(s1), action, node}), h);
        }
    }
    return nullptr;
}
