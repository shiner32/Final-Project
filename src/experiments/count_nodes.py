from final_project.problem import NQueensProblem
from final_project.search import breadthFirstSearch, depthFirstSearch, greedyBestFirstSearch
from final_project.sat import SATSolver
from final_project.plots import plot_lines
import json
import os
from z3 import Or, Not, is_true, sat
import time

class NodeCounter:
    def __init__(self, algo):
        self.algo = algo
        self.expanded_nodes = 0

    def run(self, n):
        problem = NQueensProblem(n=n, legal_only=True)
        solution = self.algo(problem)
        self.expanded_nodes = problem.expanded_nodes
        return solution

class SATTotalSolutionsCounter:
    def __init__(self, solver_name):
        self.solver_name = solver_name
        self.total_solutions = 0

    def unique_solutions(self, n):
        solver = SATSolver(n, solver_name=self.solver_name)
        solver.encode()
        self.total_solutions = 0

        if self.solver_name == "z3":
            while solver.s.check() == sat:
                model = solver.s.model()
                self.total_solutions += 1
                true_vars = [solver.z3Board[i][j] for i in range(n) for j in range(n)
                             if is_true(model.evaluate(solver.z3Board[i][j], model_completion=True))]
                solver.s.add(Or([Not(v) for v in true_vars]))
        else:
            solutions = []
            while solver.s.solve():
                model = solver.s.get_model()
                self.total_solutions += 1
                queens = [hit for hit in model if hit > 0]
                solutions.append(queens)
                solver.s.add_clause([-hit for hit in queens])
            solver.s.delete()

        return self.total_solutions

if __name__ == "__main__":
    #Try for n = 13 because 13 was the floor largest n that DFS, BFS, and GBFS could solve in a reasonable amount of time
    algos = [("DFS", depthFirstSearch), ("BFS", breadthFirstSearch), ("GBFS", greedyBestFirstSearch)]
    algo_nodes = {}
    for n in range(4, 14):
        for name, algo in algos:
            print(f"Testing {name}")
            counter = NodeCounter(algo)
            solution = counter.run(n)
            print(f"{name} solved for n={n} with {counter.expanded_nodes} expanded nodes.")
            algo_nodes[f"{name}_{n}"] = counter.expanded_nodes
    # save data
    os.makedirs("./data", exist_ok=True)
    with open("./data/node_counts.json", "w") as f:
        json.dump(algo_nodes, f, indent=4)
    # plot
    nodes_expanded = {name: {n: algo_nodes[f"{name}_{n}"] for n in range(4, 14)} for name, _ in algos}

    plot_lines(nodes_expanded, "Nodes Expanded", "Board size n", "Number of nodes expanded", "nodes_expanded_plot.png", log_y=True)

    sat_solvers = ["z3", "cadical195", "glucose42", "minisat22"]
    sat_solutions = {}
    for solver_name in sat_solvers:
        for n in range(4, 12):
            print(f"Testing {solver_name}")
            counter = SATTotalSolutionsCounter(solver_name)
            start = time.time()
            total_solutions = counter.unique_solutions(n)
            end = time.time()
            print(f"{solver_name} took {end - start:.2f} seconds to find {total_solutions} solutions for n={n}.")
            sat_solutions[f"{solver_name}_{n}"] = total_solutions
            sat_solutions[f"{solver_name}_total_time_{n}"] = end-start

    os.makedirs("./data", exist_ok=True)
    with open("./data/sat_total_solutions.json", "w") as f:
        json.dump(sat_solutions, f, indent=4)

    # plot
    times = {s: {n: sat_solutions[f"{s}_total_time_{n}"] for n in range(4, 12)} for s in sat_solvers}
    plot_lines(times, "SAT Total Time", "Board size n", "Time (sec)", "sat_total_time_plot.png")
