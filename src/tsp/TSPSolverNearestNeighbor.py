from time import time

from tsp.TSPSolver import TSPSolver, TSPEvents

class TSPSolverNearestNeighbor(TSPSolver):
    """
    TSP solver using the Nearest Neighbor heuristic.
    Starts from a random node and repeatedly visits the nearest unvisited node until all nodes are visited.
    Not guaranteed to find the optimal solution, but runs in O(n^2) time.
    """
    def __init__(self, instance):
        super().__init__(instance)
        self.unvisited = set()
        self.reset()

    def reset(self):
        super().reset()

        # Start from the top-left most node
        start_node = min(
            self.instance.nodes.keys(),
            key=lambda node: (self.instance.nodes[node][0], self.instance.nodes[node][1]),
        )
        self.best_tour = [start_node]
        self.unvisited = set(self.instance.nodes.keys())
        self.unvisited.discard(start_node)

    def solve(self):
        start_time = time.time()

        while self.step():
            pass

        end_time = time.time()
        self.time_to_solve = end_time - start_time
        return self.best_tour

    def step(self):
        if self.is_solved:
            return False
            
        if len(self.best_tour) == len(self.instance.nodes):
            # Tour is complete, return to start
            self.best_tour.append(self.best_tour[0])
            self.is_solved = True
            self.emit(TSPEvents.SOLVED, {"tour": self.best_tour, "length": self.instance.calculate_tour_length(self.best_tour)})
            return False

        last_node = self.best_tour[-1]
        
        # Find nearest unvisited node
        nearest_node = min(self.unvisited, key=lambda node: self.instance.get_distance(last_node, node))
        self.best_tour.append(nearest_node)
        self.unvisited.discard(nearest_node)

        self.emit(TSPEvents.TOUR_UPDATED, {"tour": self.best_tour, "length": self.instance.calculate_tour_length(self.best_tour)})
        return True