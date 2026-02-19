import time
from tsp.TSPSolver import TSPSolver
from itertools import permutations

class TSPSolverBruteForce(TSPSolver):
    """
    Brute-force TSP solver that generates all permutations of nodes to find the optimal tour.
    Note: This approach is computationally infeasible for large instances.
    """
    def __init__(self, instance):
        super().__init__()
        self.instance = instance

    def solve(self):

        start_time = time.time()
        
        nodes = list(self.instance.nodes.keys())
        best_tour = None
        best_length = float('inf')

        for tour in permutations(nodes):
            length = self.instance.calculate_tour_length(tour)
            if length < best_length:
                best_length = length
                best_tour = tour

        end_time = time.time()
        self.time_to_solve = end_time - start_time
        
        return list(best_tour)        