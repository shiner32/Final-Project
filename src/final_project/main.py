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

def run_search_benchmark(algo):
    n = 4
    while True:
        problem = NQueensProblem(n=n, legal_only=True) # default start
        result = algo(problem)
        result.state.draw_board()
        n += 1

def run_sat_benchmark(name):
    n = 4
    while True:
        solver = SATSolver(n, solver_name=name)
        solver.encode()
        solution = solver.solve()
        solver.draw_board(solution)
        n += 1

# entry point
def main():
    # testing logic goes here
    algos = []

    for algo in algos:
        print(f"--------------- Testing {algo.__name__.capitalize()} --------------")
        p = multiprocessing.Process(target=run_search_benchmark, name="Bench", args=(algo,))
        p.start()

        # wait for timeout
        time.sleep(TIMEOUT)

        # terminate and cleanup
        p.terminate()
        p.join()

    for name in ["z3"]:
        print(f"--------------- Testing {name} --------------")
        p = multiprocessing.Process(target=run_sat_benchmark, name="Bench", args=(name,))
        p.start()

        # wait for timeout
        time.sleep(TIMEOUT)

        # terminate and cleanup
        p.terminate()
        p.join()


if __name__ == "__main__":
    main()
