from final_project.search import breadthFirstSearch, depthFirstSearch, aStarSearch
from final_project.problem import NQueensProblem
import time
import multiprocessing

# usefule abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch

TIMEOUT = 60

def run_benchmark(algo):
    n = 4
    while True:
        problem = NQueensProblem(n=n, legal_only=True) # default start
        result = algo(problem)
        result.state.draw_board()
        n += 1

# entry point
def main():
    # testing logic goes here
    algos = [bfs, dfs, astar]

    for algo in algos:
        print(f"--------------- Testing {algo.__name__.capitalize()} --------------")
        p = multiprocessing.Process(target=run_benchmark, name="Bench", args=(algo,))
        p.start()

        # wait for timeout
        time.sleep(TIMEOUT)

        # terminate and cleanup
        p.terminate()
        p.join()



if __name__ == "__main__":
    main()
