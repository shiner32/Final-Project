from final_project.search import breadthFirstSearch, depthFirstSearch, greedyBestFirstSearch
from final_project.search_cpp import breadthFirstSearchCpp, depthFirstSearchCpp, greedyBestFirstSearchCpp
from final_project.problem import NQueensProblem
from final_project.sat import SATSolver
from final_project.plots import largest_size_plot
import time
import multiprocessing
import json
import os

# usefule abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
gbfs = greedyBestFirstSearch
bfs_cpp = breadthFirstSearchCpp
dfs_cpp = depthFirstSearchCpp
gbfs_cpp = greedyBestFirstSearchCpp

TIMEOUT = 60

def run_search_benchmark(results, algo, label):
    n = 4
    while True:
        problem = NQueensProblem(n=n, legal_only=True) # default start
        solution = algo(problem) # wait for solution
        results[label] = n # update value for problem size
        results[f"{label}_expanded_nodes"] = problem.expanded_nodes
        n += 1

def run_sat_benchmark(results, name):
    n = 4
    while True:
        solver = SATSolver(n, solver_name=name)
        solver.encode()
        solution = solver.solve() # wait for solution
        results[name] = n # update value for problem size
        n += 1

# entry point
def main():
    with multiprocessing.Manager() as manager:
        results = manager.dict() # stores highest value of problem size solved for each algo/sat
        labels = ["DFS (C++)", "BFS (C++)", "GBFS (C++)"]
        for i, algo in enumerate([dfs_cpp, bfs_cpp, gbfs_cpp]):
            print(f"Testing {labels[i]}")
            p = multiprocessing.Process(target=run_search_benchmark, name="Bench", args=(results, algo, labels[i]))
            p.start()

            # wait for timeout
            time.sleep(TIMEOUT)

            # terminate and cleanup
            p.terminate()
            p.join()

        for name in ["z3", "cadical195", "glucose42", "minisat22"]:
            print(f"Testing {name}")
            p = multiprocessing.Process(target=run_sat_benchmark, name="Bench", args=(results, name))
            p.start()

            # wait for timeout
            time.sleep(TIMEOUT)

            # terminate and cleanup
            p.terminate()
            p.join()
        # cast result from manager to normal dict
        results = dict(results)
        os.makedirs("./data", exist_ok=True)
        with open("./data/largest_size_data.json", "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4)

    largest_size_plot(results)


if __name__ == "__main__":
    main()
