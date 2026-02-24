import time

from networkx import nodes
from tsp.TSPSolver import TSPEvents, TSPSolver
from itertools import permutations

class TSPSolverBruteForce(TSPSolver):
    """
    Brute-force TSP solver that generates all permutations of nodes to find the optimal tour.
    Note: This approach is computationally infeasible for large instances.
    """
    def __init__(self, instance):
        super().__init__(instance)
        self.reset()

    def reset(self):
        super().reset()
        nodes = list(self.instance.nodes.keys())
        self.permutations = list(permutations(nodes))
        self.best_length = float('inf')

    def solve(self):
        start_time = time.time()
        
        while self.iteration < len(self.permutations):
            self.step()

        end_time = time.time()
        self.time_to_solve = end_time - start_time
        
        return list(self.best_tour)

    def step(self):
        if self.iteration >= len(self.permutations):
            self.is_solved = True
            self.emit(TSPEvents.SOLVED, {"tour": self.best_tour, "length": self.best_length})
            return False

        tour = self.permutations[self.iteration]
        length = self.instance.calculate_tour_length(tour)
        if length < self.best_length:
            self.best_length = length
            self.best_tour = tour

        self.emit(TSPEvents.TOUR_UPDATED, {"tour": self.best_tour, "length": self.best_length})
        self.iteration += 1
        return True