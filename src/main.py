"""
Main script demonstrating TSP file parsing and visualization.
"""

from parser.ParserTSPLIB import ParserTSPLIB
from tsp.TSPSolver import TSPEvents
from tsp.TSPSolverBruteForce import TSPSolverBruteForce
from tsp.TSPSolverNearestNeighbor import TSPSolverNearestNeighbor
from tsp.TSPInstance import TSPInstance
from viewer.TSPViewer import TSPViewer
from parser.TSPFileGenerator import TSPFileGenerator
from viewer.TSPViewerController import ControllerEvent

if __name__ == "__main__":
    dimension = 6
    name = f"eil{dimension}"

    # Create file if it doesn't exist
    TSPFileGenerator.create_subset_from_file(name, dimension)

    parser = ParserTSPLIB()
    parser.parse_file(f"data/{name}.tsp")
    instance = parser.to_tsp_instance()
    
    viewer = TSPViewer(instance)
    
    #solver = TSPSolverBruteForce(instance)
    solver = TSPSolverNearestNeighbor(instance)

    viewer.controller.subscribe(ControllerEvent.STEP, lambda data: solver.step())
    viewer.controller.subscribe(ControllerEvent.RESET, lambda data: solver.reset())
    solver.subscribe(TSPEvents.TOUR_UPDATED, lambda data: viewer.set_tour(data["tour"]))
    solver.subscribe(TSPEvents.SOLVED, lambda data: viewer.controller.pause())

    viewer.show()
    