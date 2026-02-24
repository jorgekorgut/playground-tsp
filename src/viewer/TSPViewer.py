"""
TSP Instance Viewer using Tkinter Canvas.
"""

from typing import List, Optional, Tuple, Dict
import math
import tkinter as tk
from tsp.TSPInstance import TSPInstance
from viewer.TSPViewerController import ControllerEvent, TSPViewerController


class TSPViewer:
    def __init__(self, instance: TSPInstance, figsize: Tuple[int, int] = (12, 10)):
        self.instance = instance
        self.figsize = figsize

        # Get node bounds
        self._calculate_bounds()
        self.tour: Optional[List[int]] = None
        self.root: Optional[tk.Tk] = None
        self.canvas: Optional[tk.Canvas] = None
        self.info_label: Optional[tk.Label] = None
        self.controller = TSPViewerController(viewer=self)  # Initialize controller early
        self.controller.subscribe(ControllerEvent.RESET, lambda data: self.reset())

    def _calculate_bounds(self) -> None:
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

    def _get_axis_limits(self) -> Tuple[float, float, float, float]:
        return self.min_x, self.max_x, self.min_y, self.max_y

    def draw(self) -> None:
        if not self.canvas:
            return

        self.canvas.delete("all")

        if self.tour:
            self._draw_tour( self.instance.nodes)

        self._draw_nodes(self.instance.nodes)

    def _to_canvas_coords(self, x: float, y: float) -> Tuple[float, float]:
        if not self.canvas:
            return x, y

        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        pad = 20

        min_x, max_x, min_y, max_y = self._get_axis_limits()
        dx = max(max_x - min_x, 1e-6)
        dy = max(max_y - min_y, 1e-6)

        scale = min((width - 2 * pad) / dx, (height - 2 * pad) / dy)

        cx = pad + (x - min_x) * scale
        # invert y for canvas
        cy = height - pad - (y - min_y) * scale
        return cx, cy

    def _draw_tour(self, node_positions: Dict[int, Tuple[float, float]]) -> None:
        if not self.canvas or len(self.tour) < 2:
            return

        for i in range(len(self.tour)):
            current_node = self.tour[i]
            next_node = self.tour[(i + 1) % len(self.tour)]

            if current_node not in node_positions or next_node not in node_positions:
                continue

            x1, y1 = node_positions[current_node]
            x2, y2 = node_positions[next_node]

            cx1, cy1 = self._to_canvas_coords(x1, y1)
            cx2, cy2 = self._to_canvas_coords(x2, y2)

            self.canvas.create_line(cx1, cy1, cx2, cy2, fill="blue", width=2, arrow=tk.LAST)

    def _draw_nodes(self, node_positions: Dict[int, Tuple[float, float]]) -> None:
        if not self.canvas:
            return

        # Draw all nodes in red
        for node_id in sorted(node_positions.keys()):
            x, y = node_positions[node_id]
            cx, cy = self._to_canvas_coords(x, y)
            r = 4
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="red", outline="darkred", width=1)

        # Highlight start node in green if tour exists
        if self.tour and len(self.tour) > 0:
            start_node = self.tour[0]
            if start_node in node_positions:
                x, y = node_positions[start_node]
                cx, cy = self._to_canvas_coords(x, y)
                r = 7
                self.canvas.create_rectangle(cx - r, cy - r, cx + r, cy + r, fill="green", outline="darkgreen", width=2)

        # Highlight end node in orange if tour exists
        if self.tour and len(self.tour) > 1:
            end_node = self.tour[-1]
            if end_node in node_positions:
                x, y = node_positions[end_node]
                cx, cy = self._to_canvas_coords(x, y)
                r = 7
                self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="orange", outline="darkorange", width=2)

    def set_tour(self, tour: List[int]) -> None:
        self.tour = tour
        self._update_info()
        self.draw()

    def _update_info(self) -> None:
        """Update the info label with tour information."""
        if not self.info_label:
            return
        
        if self.tour:
            tour_length = self.instance.calculate_tour_length(self.tour)
            info_text = f"Tour Length: {tour_length:.2f} | Nodes: {len(self.tour)}"
        else:
            info_text = f"Nodes: {len(self.instance.nodes)}"
        
        self.info_label.config(text=info_text)

    def reset(self) -> None:
        self.tour = None
        self._update_info()
        self.draw()

    def show(self) -> None:
        self.root = tk.Tk()
        self.root.title("TSP Viewer")

        # Maximize on Windows
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        # Create info panel at top
        self.info_label = tk.Label(
            self.root,
            text=f"Nodes: {len(self.instance.nodes)}",
            anchor="w",
            font=("Segoe UI", 10),
            bg="lightgray",
            padx=10,
            pady=5
        )
        self.info_label.pack(side=tk.TOP, fill=tk.X)

        # Setup controller UI with root (will pack on right side)
        self.controller.root = self.root
        self.controller._setup_ui()

        # Create canvas on left/center
        self.canvas = tk.Canvas(self.root, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Redraw on resize
        self.canvas.bind("<Configure>", lambda e: self.draw())

        # Initial draw
        self.draw()

        self.root.mainloop()