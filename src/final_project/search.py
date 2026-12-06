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
    s0 = problem.getStartState()
    frontier.push(Node(state=s0))
    reached = []
    reached.append(s0)
    # perform search
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            # check if goal
            return node
        successors = problem.getSuccessors(node.state)
        # check successors
        for successor, action, cost in successors:
            if successor not in reached:
                # if first time seeing this state
                frontier.push(Node(state=successor, action=action,
                                    parent=node))
                reached.append(successor)
    return None

def breadthFirstSearch(problem):

    frontier = util.Queue()
    s0 = problem.getStartState()
    frontier.push(Node(state=s0))
    reached = []
    reached.append(s0)
    # perform search
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            # check if goal
            return node
        successors = problem.getSuccessors(node.state)
        # check successors
        for successor, action, cost in successors:
            if successor not in reached:
                # if first time seeing this state
                frontier.push(Node(state=successor, action=action,
                                    parent=node))
                reached.append(successor)
    return None

def uniformCostSearch(problem):

    frontier = util.PriorityQueue()
    s0 = problem.getStartState()
    frontier.push(Node(state=s0), 0)
    reached = {s0:0}
    # perform search
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            # check if goal
            return node
        successors = problem.getSuccessors(node.state)
        # check successors
        for s1, action, cost in successors:
            child = Node(state=s1,action=action,
                            parent=node, pathCost=cost+node.pathCost)
            if s1 not in reached or child.pathCost < reached[s1]:
                # if first time seeing this state
                frontier.push(child, child.pathCost)
                reached[s1] = child.pathCost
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
    Prefer lower number of attacked squares in next column,
    returns infinity if there are no legal actions.

    Note: this heuristic is not admissible, but costs are equal,
    so optimality is not lost as the tree has fixed depth.
    '''
    num_attacked = state.count_attacked()
    if num_attacked == state.n:
        return 1e15 # no free squares
    return num_attacked

def aStarSearch(problem, heuristic=attackedSquaresHeuristic):

    frontier = util.PriorityQueue()
    s0 = problem.getStartState()
    frontier.push(Node(state=s0, pathCost=0), 0)
    reached = {}
    reached[s0] = 0
    # perform search
    while not frontier.isEmpty():
        node = frontier.pop()
        if problem.isGoalState(node.state):
            # check if goal
            return node
        successors = problem.getSuccessors(node.state)
        # check successors
        for s1, action, cost in successors:
            child = Node(state=s1,action=action,
                            parent=node, pathCost=node.pathCost+cost)
            if s1 not in reached or child.pathCost < reached[s1]:
                # if first time seeing this state
                frontier.push(child, child.pathCost + heuristic(child.state, problem))
                reached[s1] = child.pathCost
    return None
