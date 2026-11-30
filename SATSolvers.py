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
        self.gridSize = N
        self.pySATBoard = None
        self.z3Board = None

    def encodeZ3(self):
        self.z3Board = np.empty((self.gridSize, self.gridSize), dtype=object)
        for i in range(self.gridSize):
            for j in range(self.gridSize):
                self.z3Board[i][j] = Bool(f"b{i}{j}")

        for i in range(self.gridSize):
            self.s.add(Or([self.z3Board[i][j] for j in range(self.gridSize)]))

        for i in range(self.gridSize):
            for j in range(self.gridSize):
                for k in range(self.gridSize)[j + 1:]:
                    self.s.add(Not(And(self.z3Board[i][j], self.z3Board[i][k])))

        for j in range(self.gridSize):
            for i in range(self.gridSize):
                for k in range(self.gridSize)[i + 1:]:
                    self.s.add(Not(And(self.z3Board[i][j], self.z3Board[k][j])))

        for i in range(self.gridSize):
            for j in range(self.gridSize):
                for i_ in range(self.gridSize):
                    for j_ in range(self.gridSize):
                        if (i != i_ and j != j_) and abs(i - i_) == abs(j - j_) and i > i_:
                            self.s.add(Not(And(self.z3Board[i][j], self.z3Board[i_][j_])))

    def encodePySAT(self):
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
                for i_ in range(i):
                    for j_ in range(N):
                        if j != j_ and abs(i - i_) == abs(j - j_):
                            self.s.add_clause([-int(self.pySATBoard[i][j]), -int(self.pySATBoard[i_][j_])])

    def solve(self):
        if not self.s.solve():
            return None
        model = set(self.s.get_model())
        board = np.zeros((self.gridSize, self.gridSize), dtype=int)
        for i in range(self.gridSize):
            for j in range(self.gridSize):
                if int(self.pySATBoard[i][j]) in model:
                    board[i][j] = 1
        return board

    def close(self):
        self.s.delete()

    def z3Solver(self):
        result = self.s.check()

        if result == sat:
            assignment = self.s.model()
            r = [[assignment.evaluate(self.z3Board[i][j]) for j in range(self.gridSize)] for i in range(self.gridSize)]
            arrs = []
            for row in r:
                arrs.append([1 if cell else 0 for cell in row])

        return np.array(arrs)
    

            


'''for name in ["cadical195", "glucose42", "minisat22", "z3"]:
    solver = SATSolver(64, solver_name=name)

    if name == "z3":
        solver.encodeZ3()
        start = time.time()
        solution = solver.z3Solver()
        totalTime = time.time() - start
        print(f"=== {name} ===")
        print(solution, totalTime)
        
    else:
        solver.encodePySAT()
        start = time.time()
        solution = solver.solve()
        totalTime = time.time() - start
        print(f"=== {name} ===")
        print(solution, totalTime)
        solver.close()'''