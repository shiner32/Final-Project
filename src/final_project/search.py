from __future__ import annotations
from final_project import util
from dataclasses import dataclass

@dataclass
class Node:
    state: tuple
    action: str | None = None
    parent: Node | None = None
    pathCost: float | None = 0

def getPath(node):
    '''Converts the result node from search algorithm into a list of actions'''
    actions = []
    if node is None:
        return actions
    tracker = node
    while tracker is not None:
        if tracker.action is not None:
            actions.append(tracker.action)
        tracker = tracker.parent
    actions.reverse() # reverse as we start from finish node
    return actions

def depthFirstSearch(problem):
    frontier = util.Stack()
    frontier.push(Node(state=problem.getStartState()))
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            return node
        for s1, action, cost in problem.getSuccessors(node.state):
            frontier.push(Node(state=s1, action=action, parent=node))
    return None

def breadthFirstSearch(problem):
    frontier = util.Queue()
    frontier.push(Node(state=problem.getStartState()))
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            return node
        for s1, action, cost in problem.getSuccessors(node.state):
            frontier.push(Node(state=s1, action=action, parent=node))
    return None

def nullHeuristic(state, problem=None):
    return 0

def attackedQueensHeuristic(state, problem=None):
    '''
    Prefer lower number of queens under attack.

    Note: this heuristic has no impact if legal_only is set
    to true because this makes all states equally good. We
    manually eliminate collisions, and heuristic does not add
    information about the given state (always zero).
    '''
    return state.count_collisions()

def attackedSquaresHeuristic(state, problem=None):
    '''
    Prefer lower number of attacked squares at greater depth,
    returns infinity if there are no legal actions.

    Note: this heuristic is not admissible, but costs are equal,
    so optimality is not lost as the tree has fixed depth.
    '''
    num_attacked = state.count_attacked()
    k = len(state.queens)
    n = state.n
    if num_attacked == state.n and k < n:
        return 1e15 # no free squares
    return num_attacked + n * (n - k)

def greedyBestFirstSearch(problem, heuristic=attackedSquaresHeuristic):
    frontier = util.PriorityQueue()
    s0 = problem.getStartState()
    frontier.push(Node(state=s0), heuristic(s0))
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            return node
        for s1, action, cost in problem.getSuccessors(node.state):
            if len(s1.queens) < s1.n and s1.count_attacked() == s1.n:
                continue
            frontier.push(Node(state=s1, action=action, parent=node), heuristic(s1))
    return None
