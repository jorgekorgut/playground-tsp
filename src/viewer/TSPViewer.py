"""
TSP Instance Viewer with zoom and pan capabilities.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import List, Optional, Tuple, Dict
import math
from tsp.TSPInstance import TSPInstance


class TSPViewer:
    """Interactive viewer for TSP instances with zoom and pan functionality."""

    def __init__(self, instance: TSPInstance, figsize: Tuple[int, int] = (12, 10)):
        self.instance = instance
        self.figsize = figsize

        # Get node bounds
        self._calculate_bounds()

        # Initialize tour before creating controls
        self.tour: Optional[List[int]] = None

        # Create figure and axes
        self.fig, self.ax = plt.subplots(figsize=figsize)
        self.fig.suptitle(self._get_title(), fontsize=14, fontweight='bold')

        # Create info text display
        self.info_text = self.fig.text(0.02, 0.95, "", fontsize=10, family='monospace')

        # Draw initial state
        self.draw()

    def _calculate_bounds(self) -> None:
        """Calculate the bounds of the TSP instance."""
        if not self.instance.nodes:
            # For instances without coordinates, use unit circle bounds
            self.min_x = self.min_y = -1.5
            self.max_x = self.max_y = 1.5
            return

        xs = [x for x, y in self.instance.nodes.values()]
        ys = [y for x, y in self.instance.nodes.values()]

        self.min_x = min(xs)
        self.max_x = max(xs)
        self.min_y = min(ys)
        self.max_y = max(ys)

        # Add padding
        padding_x = (self.max_x - self.min_x) * 0.1 or 1
        padding_y = (self.max_y - self.min_y) * 0.1 or 1

        self.min_x -= padding_x
        self.max_x += padding_x
        self.min_y -= padding_y
        self.max_y += padding_y

    def _get_title(self) -> str:
        """Generate title for the visualization."""
        return f"TSP Instance: {self.instance.name} (Dimension: {self.instance.dimension})"

    def _update_info_text(self) -> None:
        """Update the info text display."""
        info = f"Nodes: {len(self.instance.nodes)}"
        if self.instance.edges:
            info += f" | Edges: {len(self.instance.edges)}"
        if self.tour:
            tour_length = self.instance.calculate_tour_length(self.tour)
            info += f" | Tour Length: {tour_length:.2f}"
        self.info_text.set_text(info)

    def _get_axis_limits(self) -> Tuple[float, float, float, float]:
        """Calculate axis limits."""
        return self.min_x, self.max_x, self.min_y, self.max_y

    def _get_node_positions(self) -> Dict[int, Tuple[float, float]]:
        """
        Get node positions.
        For instances with coordinates, use the coordinates.
        For instances without coordinates, generate a circular layout.
        """
        if self.instance.nodes:
            return self.instance.nodes
        
        # Generate circular layout for EXPLICIT edge weight instances
        # Extract unique node IDs from edge tuples
        node_ids_set = set()
        for (node1, node2) in self.instance.edges.keys():
            node_ids_set.add(node1)
            node_ids_set.add(node2)
        
        node_ids = sorted(node_ids_set) if node_ids_set else list(range(1, self.instance.dimension + 1))
        
        # Create circular layout
        positions = {}
        num_nodes = self.instance.dimension
        radius = 1.0
        
        for i, node_id in enumerate(node_ids):
            angle = 2 * math.pi * i / num_nodes
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            positions[node_id] = (x, y)
        
        # Also add any missing nodes
        for node_id in range(1, self.instance.dimension + 1):
            if node_id not in positions:
                i = node_id - 1
                angle = 2 * math.pi * i / num_nodes
                x = radius * math.cos(angle)
                y = radius * math.sin(angle)
                positions[node_id] = (x, y)
        
        return positions

    def draw(self) -> None:
        """Draw the TSP instance."""
        self.ax.clear()

        # Set axis limits
        left, right, bottom, top = self._get_axis_limits()
        self.ax.set_xlim(left, right)
        self.ax.set_ylim(bottom, top)
        self.ax.set_aspect('equal')

        # Draw grid
        self.ax.grid(True, alpha=0.3, linestyle='--')

        # Get node positions
        node_positions = self._get_node_positions()
        
        # Draw tour if available
        if self.tour:
            self._draw_tour(node_positions)

        # Draw nodes
        self._draw_nodes(node_positions)

        # Update info text
        self._update_info_text()

        self.fig.canvas.draw_idle()

    def _draw_tour(self, node_positions: Dict[int, Tuple[float, float]]) -> None:
        """Draw the tour as lines connecting nodes with arrows showing direction."""
        if len(self.tour) < 2:
            return

        # Draw tour path segments with arrows to show direction
        for i in range(len(self.tour)):
            current_node = self.tour[i]
            next_node = self.tour[(i + 1) % len(self.tour)]
            
            if current_node not in node_positions or next_node not in node_positions:
                continue
            
            x1, y1 = node_positions[current_node]
            x2, y2 = node_positions[next_node]
            
            # Draw tour line
            self.ax.plot([x1, x2], [y1, y2], 'b-', linewidth=1.5, alpha=0.6)
            
            # Add arrow to show direction
            dx = x2 - x1
            dy = y2 - y1
            self.ax.arrow(x1 + 0.5 * dx, y1 + 0.5 * dy, 0.1 * dx, 0.1 * dy,
                         head_width=abs(dx) * 0.05, head_length=abs(dy) * 0.05,
                         fc='blue', ec='blue', alpha=0.6)

    def _draw_nodes(self, node_positions: Dict[int, Tuple[float, float]]) -> None:
        """Draw the nodes with special markers for start and end of tour."""
        if not node_positions:
            # For EXPLICIT edge weight type, no coordinates available
            if self.instance.edge_weight_type == "EXPLICIT":
                self.ax.text(0.5, 0.5, "No node positions available", 
                           ha='center', va='center', transform=self.ax.transAxes, fontsize=12)
            return

        xs = []
        ys = []
        
        for node_id in sorted(node_positions.keys()):
            x, y = node_positions[node_id]
            xs.append(x)
            ys.append(y)

        # Draw all nodes in red
        self.ax.scatter(xs, ys, c='red', s=50, zorder=5, edgecolors='darkred', linewidth=1)
        
        # Highlight start node in green if tour exists
        if self.tour and len(self.tour) > 0:
            start_node = self.tour[0]
            if start_node in node_positions:
                x, y = node_positions[start_node]
                self.ax.scatter([x], [y], c='green', s=150, zorder=6, marker='s', 
                              edgecolors='darkgreen', linewidth=2, label='Start')
        
        # Highlight end node in orange if tour exists
        if self.tour and len(self.tour) > 1:
            end_node = self.tour[-1]
            if end_node in node_positions:
                x, y = node_positions[end_node]
                self.ax.scatter([x], [y], c='orange', s=150, zorder=6, marker='*', 
                              edgecolors='darkorange', linewidth=2, label='End')

    def set_tour(self, tour: List[int]) -> None:
        """
        Set and display a tour.

        Args:
            tour: List of node IDs representing the tour
        """
        self.tour = tour
        self.draw()

    def show(self) -> None:
        """Display the viewer window."""
        # Maximize the window
        mng = plt.get_current_fig_manager()
        try:
            # Try Qt backend
            mng.window.showMaximized()
        except:
            try:
                # Try tkinter backend
                mng.window.state('zoomed')
            except:
                # Fallback for other backends
                pass
        plt.show()

    def save(self, filepath: str) -> None:
        """
        Save the current visualization to a file.

        Args:
            filepath: Path to save the image
        """
        self.fig.savefig(filepath, dpi=150, bbox_inches='tight')
        print(f"Figure saved to {filepath}")
