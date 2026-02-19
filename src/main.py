"""
Main script demonstrating TSP file parsing and visualization.
"""

from parser.ParserTSPLIB import ParserTSPLIB
from tsp.TSPSolverBruteForce import TSPSolverBruteForce
from tsp.TSPInstance import TSPInstance
from viewer.TSPViewer import TSPViewer
from parser.TSPFileGenerator import TSPFileGenerator

def parse_single_file(filepath: str) -> TSPInstance:
    parser = ParserTSPLIB()
    parser.parse_file(filepath)
    return parser.to_tsp_instance()

if __name__ == "__main__":
    try:
        name = "eil10"
        dimension = 10

        # Create file if it doesn't exist
        TSPFileGenerator.create_subset_from_file(name, dimension)

        instance = parse_single_file(f"data/{name}.tsp")

        solver = TSPSolverBruteForce(instance)

        tour = solver.solve()
        print(f"Execution time: {solver.time_to_solve:.4f} seconds")
        
        viewer = TSPViewer(instance)
        viewer.set_tour(tour)
        viewer.show()
    except Exception as e:
        print(f"Error parsing file: {e}")
