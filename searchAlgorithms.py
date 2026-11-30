import util

class SearchAgents():
    def __init__(self, problem):
        self.problem = problem

    def depthFirstSearch(problem):
    

        frontier = util.Stack()
        start = problem.getStartState()
        frontier.push((start, []))
        reached = {start:1}

        while not frontier.isEmpty():
            state, actions = frontier.pop()

            if problem.isGoalState(state):
                return actions

            for successor, action, actionCost in problem.getSuccessors(state):
                if successor not in reached:
                    reached[successor] = 1
                    frontier.push((successor, actions + [action]))


    def breadthFirstSearch(problem):
        
        frontier = util.Queue()
        start = problem.getStartState()
        frontier.push((start, []))
        reached = {start:1}

        while not frontier.isEmpty():
            state, actions = frontier.pop()

            if problem.isGoalState(state):
                return actions

            for successor, action, actionCost in problem.getSuccessors(state):
                if successor not in reached:
                    reached[successor] = 1
                    frontier.push((successor, actions + [action]))

    def uniformCostSearch(problem):
        
        frontier = util.PriorityQueue()
        start = problem.getStartState()
        frontier.push((start, [], 0), 0)
        reached = {start:0}

        while not frontier.isEmpty():
            state, actions, pathCost = frontier.pop()
        
            if problem.isGoalState(state):
                return actions
            
            for successor, action, actionCost in problem.getSuccessors(state):
                c = pathCost + actionCost

                child = (successor, actions + [action], c)
                if successor not in reached or c < reached[successor]:
                    reached[successor] = c
                    frontier.push(child, c)


    def nullHeuristic(state, problem=None):
        return 0

    def aStarSearch(problem, heuristic=nullHeuristic):
        
        frontier = util.PriorityQueue()
        start = problem.getStartState()
        frontier.push((start, [], 0), heuristic(start, problem))
        reached = {start:0}

        while not frontier.isEmpty():
            state, actions, pathCost = frontier.pop()
        
            if problem.isGoalState(state):
                return actions
            
            for successor, action, actionCost in problem.getSuccessors(state):
                c = pathCost + actionCost

                child = (successor, actions + [action], c)
                if successor not in reached or c < reached[successor]:
                    reached[successor] = c
                    frontier.push(child, c + heuristic(successor, problem))

