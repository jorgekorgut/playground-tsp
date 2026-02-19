"""
TSP Instance data structure for storing parsed TSP problem data.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple
import math


@dataclass
class TSPInstance:
    """Represents a single TSP problem instance."""

    name: str
    dimension: int
    nodes: Dict[int, Tuple[float, float]]
    comment: str = ""
    type: str = "TSP"
    edge_weight_type: str = "EUC_2D"
    edges: Dict[Tuple[int, int], float] = field(default_factory=dict)

    def get_node_coordinates(self, node_id: int) -> Tuple[float, float]:
        """Get the (x, y) coordinates of a node."""
        return self.nodes[node_id]

    def get_all_nodes(self) -> List[int]:
        """Get list of all node IDs."""
        return list(self.nodes.keys())

    def get_distance(self, node1: int, node2: int) -> float:
        """
        Calculate distance between two nodes.
        Supports EUC_2D, CEIL_2D, GEO, and EXPLICIT.
        """
        if node1 == node2:
            return 0.0

        # For EXPLICIT edge weights, look up in edges dictionary
        if self.edge_weight_type == "EXPLICIT":
            edge_key = tuple(sorted([node1, node2]))
            if edge_key in self.edges:
                return self.edges[edge_key]
            elif (node1, node2) in self.edges:
                return self.edges[(node1, node2)]
            elif (node2, node1) in self.edges:
                return self.edges[(node2, node1)]
            else:
                # Edge not found, return 0
                return 0.0

        # For coordinate-based distances
        if node1 not in self.nodes or node2 not in self.nodes:
            return 0.0

        x1, y1 = self.nodes[node1]
        x2, y2 = self.nodes[node2]

        if self.edge_weight_type == "EUC_2D":
            return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
        elif self.edge_weight_type == "CEIL_2D":
            return math.ceil(math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2))
        elif self.edge_weight_type == "GEO":
            # Geographic distance (latitude/longitude)
            return self._geo_distance(x1, y1, x2, y2)
        else:
            # Default to Euclidean
            return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    def _geo_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate geographic distance using the Earth radius."""
        RRR = 6378.388
        q1 = math.cos(math.radians(lon1 - lon2))
        q2 = math.cos(math.radians(lat1 - lat2))
        q3 = math.cos(math.radians(lat1 + lat2))
        return int(RRR * math.acos(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)) + 1.0)

    def calculate_tour_length(self, tour: List[int]) -> float:
        """
        Calculate the total length of a tour.

        Args:
            tour: List of node IDs representing the tour

        Returns:
            Total tour length
        """
        if len(tour) < 2:
            return 0.0

        total = 0.0
        for i in range(len(tour)):
            next_i = (i + 1) % len(tour)
            total += self.get_distance(tour[i], tour[next_i])

        return total

    def __repr__(self) -> str:
        return (f"TSPInstance(name='{self.name}', dimension={self.dimension}, "
                f"type='{self.type}', edge_weight_type='{self.edge_weight_type}')")