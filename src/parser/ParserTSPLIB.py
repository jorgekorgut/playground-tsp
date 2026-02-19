"""
Parser for TSPLIB format files (.tsp)
Handles reading and parsing Traveling Salesman Problem instances in TSPLIB format.
"""

from pathlib import Path
from typing import Dict, List, Tuple, Optional
from tsp.TSPInstance import TSPInstance


class ParserTSPLIB:
    """Parser for TSPLIB format TSP files."""

    def __init__(self):
        self.name: str = ""
        self.comment: str = ""
        self.type: str = ""
        self.dimension: int = 0
        self.edge_weight_type: str = ""
        self.display_data_type: str = ""
        self.nodes: Dict[int, Tuple[float, float]] = {}
        self.edges: Dict[Tuple[int, int], float] = {}

    def parse_file(self, filepath: str) -> 'ParserTSPLIB':
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        with open(filepath, 'r') as f:
            self._parse_content(f.read())

        return self

    def _parse_content(self, content: str) -> None:
        lines = content.strip().split('\n')
        idx = 0

        # Parse header section
        while idx < len(lines):
            line = lines[idx].strip()
            idx += 1

            if not line or line.startswith('#'):
                continue

            if line.upper().startswith('EOF'):
                break
            
            # Handle section headers without colons (NODE_COORD_SECTION, etc.)
            if ':' not in line:
                key = line.strip().upper()
                if key == 'NODE_COORD_SECTION':
                    idx = self._parse_node_coords(lines, idx)
                elif key == 'EDGE_WEIGHT_SECTION':
                    raise NotImplementedError("EDGE_WEIGHT_SECTION parsing is not implemented")
                elif key == 'DISPLAY_DATA_SECTION':
                    idx = self._skip_section(lines, idx)
                continue

            # Handle header lines with colons
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().upper()
                value = value.strip()

                if key == 'NAME':
                    self.name = value
                elif key == 'COMMENT':
                    self.comment = value
                elif key == 'TYPE':
                    self.type = value
                elif key == 'DIMENSION':
                    self.dimension = int(value)
                elif key == 'EDGE_WEIGHT_TYPE':
                    self.edge_weight_type = value
                elif key == 'DISPLAY_DATA_TYPE':
                    self.display_data_type = value

    def _parse_node_coords(self, lines: List[str], start_idx: int) -> int:
        idx = start_idx
        while idx < len(lines):
            line = lines[idx].strip()
            idx += 1

            if not line or line.startswith('#'):
                continue

            if line.upper().startswith('EOF'):
                break

            # Check if we've reached another section
            if ':' in line and any(keyword in line.upper() for keyword in
                                   ['EDGE_WEIGHT', 'DISPLAY_DATA', 'DEPOT', 'DEMAND']):
                return idx - 1

            try:
                parts = line.split()
                if len(parts) >= 3:
                    node_id = int(parts[0])
                    x = float(parts[1])
                    y = float(parts[2])
                    self.nodes[node_id] = (x, y)
            except (ValueError, IndexError):
                continue

        return idx

    def _skip_section(self, lines: List[str], start_idx: int) -> int:
        """Skip a section until EOF or next section marker."""
        idx = start_idx
        while idx < len(lines):
            line = lines[idx].strip()
            idx += 1

            if line.upper().startswith('EOF'):
                break

            if ':' in line:
                return idx - 1

        return idx

    def get_nodes(self) -> Dict[int, Tuple[float, float]]:
        """Get all nodes as a dictionary {node_id: (x, y)}."""
        return self.nodes

    def get_node_list(self) -> List[Tuple[int, float, float]]:
        """Get nodes as a list of (node_id, x, y) tuples."""
        return [(node_id, x, y) for node_id, (x, y) in sorted(self.nodes.items())]

    def get_dimension(self) -> int:
        """Get the number of nodes."""
        return self.dimension

    def get_name(self) -> str:
        """Get the problem name."""
        return self.name

    def get_comment(self) -> str:
        """Get the problem comment."""
        return self.comment

    def __repr__(self) -> str:
        return (f"TSPInstance(name={self.name}, dimension={self.dimension}, "
                f"type={self.type}, edge_weight_type={self.edge_weight_type})")


    def to_tsp_instance(self) -> TSPInstance:
        """
        Convert parsed data to a TSPInstance object.

        Returns:
            TSPInstance object with the parsed data
        """
        return TSPInstance(
            name=self.name,
            dimension=self.dimension,
            nodes=self.nodes,
            comment=self.comment,
            type=self.type,
            edge_weight_type=self.edge_weight_type,
            edges=self.edges
        )
