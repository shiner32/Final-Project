class BoardState:

    def __init__(self, size=4, start_state=None):
        # Note: (0,0) places queen to top left corner of the board
        self.n = size # size of the board
        self.attacked_rows = []
        if start_state is not None:
            # start state is queen positions (r, c) pairs
            if len(start_state) > self.n:
                raise ValueError("Error: Invalid start state given.")
            # checking no gaps and finding curr_col
            start_state = sorted(start_state, key=lambda x: x[1])
            for idx in range(len(start_state)):
                if start_state[idx][1] != idx:
                    # column does not match index of the queen
                    raise ValueError("Error: Invalid start state given.")
                self.attacked_rows.append(start_state[idx][0])
            self.queens = start_state # list of queen positions (stores r,c tuples)
        else:
            self.queens = []
        self.curr_col = len(self.queens)

    def draw_board(self):
        print(f"Board state (col: {self.curr_col}, n: {self.n}, num_queens: {len(self.queens)}):")
        for r in range(self.n):
            print(f"{r}: ", end="")
            for c in range(self.n):
                matched = False
                for qr ,qc in self.queens:
                    if qr == r and qc == c:
                        print("| Q ", end="")
                        matched = True
                if not matched:
                    print("|   ", end="")
            print("|")

    def count_attacked(self):
        # number of attacked squares in the next column
        if len(self.queens) == 0:
            return 0
        count = 0
        c = self.curr_col
        if c == self.n:
            return 0
        for r in range(self.n):
            if r in self.attacked_rows:
                count += 1
            for q in self.queens:
                if self.is_attacked(q, (r,c)):
                    count += 1
                    break
        return count

    def is_attacked(self, q1, q2):
        r1, c1 = q1 # expect a tuple
        r2, c2 = q2
        # 3 cases: same row, same col, or same diag
        if r1 == r2:
            return True
        if c1 == c2:
            return True
        slope = (c1 - c2) / (r1 - r2)
        if slope == 1 or slope == -1:
            # diagonal invariant is slope +-1
            return True

        return False

    def place_queen(self, q):
        r, c = q
        if c != self.curr_col:
            raise ValueError("Error: Queen must be placed in the next free column.")
        self.queens.append(q)
        self.attacked_rows.append(r)
        self.curr_col += 1

    def count_collisions(self):
        count = 0
        for idx, q1 in enumerate(self.queens):
            for q2 in self.queens[idx+1:]:
                if self.is_attacked(q1, q2):
                    count += 1
        return count

class NQueensProblem:

    def __init__(self, n, start=None, legal_only=False):
        if n < 4:
            raise ValueError("n must be at least 4")
        if start is not None:
            self.start = start
        else:
            self.start = BoardState(size=n)

        self.legal_only = legal_only
        # TODO: implement legal only action selection

    def isGoalState(self, state):
        return len(state.queens) == state.n and state.count_collisions() == 0

    def getStartState(self):
        return self.start

    def getActions(self, state):
        if len(state.queens) >= state.n:
            return []
        # output all actions (includes attacked squares)
        if self.legal_only:
            actions = []
            for r in range(state.n):
                if r in state.attacked_rows:
                    continue
                move = (r, state.curr_col)
                # append if first queen
                if len(state.queens) == 0:
                    actions.append(move)
                # append only if safe
                for q in state.queens:
                    if not state.is_attacked(q, move):
                        actions.append(move)
            return actions

        return [(r, state.curr_col) for r in range(state.n)]

    def getSuccessors(self, state):
        n = state.n
        start = state.queens
        successors = []
        actions = self.getActions(state)
        for a in actions:
            suc = BoardState(size=n, start_state=start)
            suc.place_queen(a)
            successors.append((suc, a, 1))
        return successors

    def getCostOfActions(self, actions):

        if actions is None:
            return 999999
        state = self.getStartState()
        for a in actions:
            if a not in self.getActions(state):
                return 999999
            state = self.getResult(state, a)
        return len(actions)
