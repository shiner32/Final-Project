from final_project.search import breadthFirstSearch, depthFirstSearch, aStarSearch
from final_project.problem import NQueensProblem
from final_project.sat import SATSolver
import time
import multiprocessing

# usefule abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch

TIMEOUT = 60

def run_search_benchmark(results, algo):
    n = 4
    while True:
        problem = NQueensProblem(n=n, legal_only=True) # default start
        result = algo(problem) # wait for solution
        result[algo] = n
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
        # testing logic goes here
        algos = []
        for algo in algos:
            print(f"Testing {algo.__name__}")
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

    print(results)


if __name__ == "__main__":
    main()
