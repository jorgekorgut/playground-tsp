from dataclasses import dataclass
from typing import List

from tsp.TSPInstance import TSPInstance

@dataclass
class TSPSolver:
    """Base class for TSP solvers."""
    time_to_solve: float = 0.0
    
    def solve(self, instance: TSPInstance) -> List[int]:
        """
        Solve the TSP instance and return a tour.
        
        Args:
            instance: The TSPInstance to solve.
        
        Returns:
            A list of node IDs representing the tour order.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")
    
    