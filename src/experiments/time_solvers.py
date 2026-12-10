from final_project.search import breadthFirstSearch, depthFirstSearch, greedyBestFirstSearch
from final_project.search_cpp import breadthFirstSearchCpp, depthFirstSearchCpp, greedyBestFirstSearchCpp
from final_project.problem import NQueensProblem
from final_project.sat import SATSolver
from final_project.plots import largest_size_plot, runtime_plot, paired_size_plot
import time
import multiprocessing
import json
import os

# useful abbreviations
dispatch = {
    "BFS": breadthFirstSearch,
    "DFS": depthFirstSearch,
    "GBFS": greedyBestFirstSearch,
    "BFS (C++)": breadthFirstSearchCpp,
    "DFS (C++)": depthFirstSearchCpp,
    "GBFS (C++)": greedyBestFirstSearchCpp
}

TIMEOUT = 5

def run_search_benchmark(results, algo):
    n = 4
    while True:
        problem = NQueensProblem(n=n, legal_only=True) # default start
        solution = dispatch[algo](problem) # wait for solution
        results[algo] = n # update value for problem size
        results[f"{algo}_expanded_nodes"] = problem.expanded_nodes
        n += 1

def run_sat_benchmark(results, name):
    n = 4
    while True:
        solver = SATSolver(n, solver_name=name)
        solver.encode()
        solution = solver.solve() # wait for solution
        results[name] = n # update value for problem size
        n += 1

if __name__ == "__main__":
    '''Timed runtime scaling benchmark'''
    runtimes = {
        "minisat22": [],
        "cadical195": [],
        "glucose42": [],
        "z3": [],
        "DFS": [],
        "BFS": [],
        "GBFS": [],
    }
    for n in range(4, 21):
        for key in runtimes.keys():
            if key == "BFS" and n > 13:
                continue # skip blow up for BFS
            if key not in ["DFS", "BFS", "GBFS"]:
                solver = SATSolver(n, solver_name=key)
                solver.encode()
                t0 = time.time()
                solution = solver.solve() # wait for solution
            else:
                problem = NQueensProblem(n=n, legal_only=True) # default start
                t0 = time.time()
                solution = dispatch[key](problem) # wait for solution
            runtimes[key].append((n, time.time() - t0)) # append (n, time) pair

    os.makedirs("./data", exist_ok=True)
    with open("./data/runtime_data.json", "w", encoding="utf-8") as file:
        json.dump(runtimes, file, indent=4)

    runtime_plot(runtimes) # plot

    '''Timed problem size benchmark'''
    with multiprocessing.Manager() as manager:
        results = manager.dict() # stores highest value of problem size solved for each algo/sat
        for algo in ["DFS", "BFS", "GBFS"]:
            print(f"Testing {algo}")
            p = multiprocessing.Process(target=run_search_benchmark, name="Bench", args=(results, algo))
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

    # clean up data before plotting
    filtered = {k: v for k, v in results.items() if not k.endswith("_expanded_nodes")}
    largest_size_plot(filtered) # plot
