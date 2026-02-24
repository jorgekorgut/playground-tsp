from dataclasses import dataclass
from typing import List

from tsp.TSPInstance import TSPInstance
from utils.EventEmitter import EventEmitter
from enum import Enum

class TSPEvents(Enum):
    """Events emitted by TSPSolvers."""
    TOUR_UPDATED = "tour_updated"
    SOLVED = "solved"

@dataclass
class TSPSolver(EventEmitter):
    """Base class for TSP solvers."""
    time_to_solve: float = 0.0
    
    best_tour: List[int] = None

    iteration: int = 0

    is_solved: bool = False

    def __init__(self, instance: TSPInstance):
        super().__init__() 
        self.instance = instance
    
    def solve(self, instance: TSPInstance) -> List[int]:
        """
        Solve the TSP instance and return a tour.
        
        Args:
            instance: The TSPInstance to solve.
        
        Returns:
            A list of node IDs representing the tour order.
        """
        raise NotImplementedError("This method should be implemented by subclasses.")
    
    def reset(self):
        """Reset the solver to its initial state."""
        self.time_to_solve = 0.0
        self.best_tour = None
        self.iteration = 0
        self.is_solved = False

    def step(self):
        """
        Perform a single step of the solver.
        """
        pass