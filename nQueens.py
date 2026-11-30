import argparse
import sys
from searchAlgorithms import SearchProblem


def attacks(c1, r1, c2, r2):
    return r1 == r2 or abs(r1 - r2) == abs(c1 - c2)

def is_safe(state, row):  
    col = len(state)
    return all(not attacks(c, r, col, row) for c, r in enumerate(state))

def conflicting_pairs(state):
    pairs = []
    for c1 in range(len(state)):
        for c2 in range(c1 + 1, len(state)):
            if attacks(c1, state[c1], c2, state[c2]):
                pairs.append((c1, c2))
    return pairs

def num_conflicts(state):
    return len(conflicting_pairs(state))



class NQueensProblem(SearchProblem):
    
    def __init__(self, n, safe_only=False):
        if n < 1:
            raise ValueError("n must be at least 1")
        self.n = n
        self.safe_only = safe_only
        self._expanded = 0  

    def getStartState(self):
        return ()

    def isGoalState(self, state):

        return len(state) == self.n and num_conflicts(state) == 0

    def getActions(self, state):

        if len(state) >= self.n:
            return []
        if self.safe_only:
            return [r for r in range(self.n) if is_safe(state, r)]
        return list(range(self.n))

    def getResult(self, state, action):

        return state + (action,)

    def getSuccessors(self, state):

        self._expanded += 1
        return [(self.getResult(state, a), a, 1) for a in self.getActions(state)]

    def getCostOfActions(self, actions):

        if actions is None:
            return 999999
        state = self.getStartState()
        for a in actions:
            if a not in self.getActions(state):
                return 999999
            state = self.getResult(state, a)
        return len(actions)



