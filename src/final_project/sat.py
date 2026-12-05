from z3 import Solver as z3Solver
from z3 import Or, Bool, Not, And, sat
import numpy as np
from pysat.solvers import Solver
import time

class SATSolver:
    def __init__(self, N, solver_name="cadical195"):
        if solver_name == "z3":
            self.s = z3Solver()
        else:
            self.s = Solver(name=solver_name)
        self._name = solver_name
        self.gridSize = N
        self.pySATBoard = None
        self.z3Board = None

    def draw_board(self, solution):
        print(f"Board state (n: {self.gridSize}):")
        for r in range(self.gridSize):
            for c in range(self.gridSize):
                if solution[r][c]:
                    print("| Q ", end="")
                else:
                    print("|   ", end="")
            print("|")

    def encode(self):
        if self._name == "z3":
            self.z3Board = np.empty((self.gridSize, self.gridSize), dtype=object)

            # init variables
            for i in range(self.gridSize):
                for j in range(self.gridSize):
                    self.z3Board[i][j] = Bool(f"b{i}{j}")

            # at least one queen per row
            for i in range(self.gridSize):
                self.s.add(Or([self.z3Board[i][j] for j in range(self.gridSize)]))

            # at most one queen per row
            for i in range(self.gridSize):
                for j in range(self.gridSize):
                    for k in range(j+1, self.gridSize):
                        self.s.add(Not(And(self.z3Board[i][j], self.z3Board[i][k])))

            # at most one queen per col
            for j in range(self.gridSize):
                for i in range(self.gridSize):
                    for k in range(i+1, self.gridSize):
                        self.s.add(Not(And(self.z3Board[i][j], self.z3Board[k][j])))

            # at most one queen per diagonal
            for i in range(self.gridSize):
                for j in range(self.gridSize):
                    for i1 in range(self.gridSize):
                        for j1 in range(self.gridSize):
                            if (i != i1 and j != j1) and abs(i - i1) == abs(j - j1) and i > i1:
                                self.s.add(Not(And(self.z3Board[i][j], self.z3Board[i1][j1])))
        else:
            N = self.gridSize
            self.pySATBoard = np.arange(1, N * N + 1, dtype=int).reshape((N, N))

            for i in range(N):
                self.s.add_clause([int(self.pySATBoard[i][j]) for j in range(N)])

            for i in range(N):
                for j in range(N):
                    for k in range(j + 1, N):
                        self.s.add_clause([-int(self.pySATBoard[i][j]), -int(self.pySATBoard[i][k])])

            for j in range(N):
                for i in range(N):
                    for k in range(i + 1, N):
                        self.s.add_clause([-int(self.pySATBoard[i][j]), -int(self.pySATBoard[k][j])])

            for i in range(N):
                for j in range(N):
                    for i1 in range(i):
                        for j1 in range(N):
                            if j != j1 and abs(i - i1) == abs(j - j1):
                                self.s.add_clause([-int(self.pySATBoard[i][j]), -int(self.pySATBoard[i1][j1])])


    def solve(self):
        if self._name == "z3":
            result = self.s.check()
            if result == sat:
                assignment = self.s.model()
                r = [[assignment.evaluate(self.z3Board[i][j]) for j in range(self.gridSize)] for i in range(self.gridSize)]
                arrs = []
                for row in r:
                    arrs.append([1 if cell else 0 for cell in row])
            return np.array(arrs)
        # other solver
        if not self.s.solve():
            return None
        model = set(self.s.get_model())
        board = np.zeros((self.gridSize, self.gridSize), dtype=int)
        for i in range(self.gridSize):
            for j in range(self.gridSize):
                if int(self.pySATBoard[i][j]) in model:
                    board[i][j] = 1
        return board
