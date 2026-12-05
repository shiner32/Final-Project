class BoardState:

    def __init__(self, size=4, start_state=None):
        # Note: (0,0) places queen to top left corner of the board
        self.n = size # size of the board
        self.curr_col= 0 # current row to place a queen
        if start_state is not None:
            # start state is queen positions (r, c) pairs
            if len(start_state) > self.n:
                raise ValueError("Error: Invalid start state given.")
            self.queens = start_state # list of queen positions (stores r,c tuples)
        else:
            self.queens = []

    def draw_board(self):
        print("Board state:")
        for r in range(self.n):
            for c in range(self.n):
                matched = False
                for qr ,qc in self.queens:
                    if qr == r and qc == c:
                        print("| Q ", end="")
                        matched = True
                if not matched:
                    print("|   ", end="")
            print("|")

    def is_attacked(self, queen_pos):
        qr, qc = queen_pos # expect a tuple
        # 3 cases: same row, same col, or same diag
        for qr_other, qc_other in self.queens:
            if qr == qr_other:
                return True
            if qc == qc_other:
                return True
            # diagonal invariant is slope +-1
            slope = (qc_other - qc) / (qr_other - qr)
            if slope == 1 or slope == -1:
                return True
        return False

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

class NQueensProblem:

    def __init__(self, n, safe_only=False):
        if n < 4:
            raise ValueError("n must be at least 4")
        self.state = BoardState(size=n)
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
