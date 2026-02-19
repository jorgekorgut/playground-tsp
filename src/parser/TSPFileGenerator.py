"""Utility to generate smaller TSP files from larger ones."""

from pathlib import Path
from typing import Optional


class TSPFileGenerator:
    """Generate TSP files by extracting subsets from larger instances."""
    
    @staticmethod
    def create_subset_from_file(
        target_name: str,
        target_dimension: int,
        source_name: Optional[str] = None,
        data_dir: str = "data"
    ) -> bool:
        """
        Create a smaller TSP file by extracting nodes from a larger file.
        
        Args:
            target_name: Name of the TSP file to create (e.g., 'eil15')
            target_dimension: Number of nodes to extract
            source_name: Name of the source TSP file (e.g., 'eil101'). 
                        If None, tries to find a compatible larger file.
            data_dir: Directory containing TSP files
            
        Returns:
            True if file was created or already exists, False if creation failed
        """
        target_path = Path(data_dir) / f"{target_name}.tsp"
        
        # If file already exists, nothing to do
        if target_path.exists():
            print(f"File {target_path} already exists")
            return True
        
        # Find source file if not specified
        if source_name is None:
            source_name = TSPFileGenerator._find_source_file(
                target_name, target_dimension, data_dir
            )
        
        if source_name is None:
            print(f"Could not find source file for {target_name}")
            return False
        
        source_path = Path(data_dir) / f"{source_name}.tsp"
        
        if not source_path.exists():
            print(f"Source file {source_path} not found")
            return False
        
        # Read source file and extract subset
        return TSPFileGenerator._extract_and_save(
            source_path, target_path, target_name, target_dimension
        )
    
    @staticmethod
    def _find_source_file(target_name: str, target_dim: int, data_dir: str) -> Optional[str]:
        """Find a suitable source file with more points than target."""
        # Map of potential sources by prefix
        sources = {
            'eil': ['eil101', 'eil51', 'eil76']
        }
        
        # Get prefix from target name
        prefix = ''.join(c for c in target_name if not c.isdigit())
        
        if prefix in sources:
            for source_name in sources[prefix]:
                source_path = Path(data_dir) / f"{source_name}.tsp"
                if source_path.exists():
                    # Extract dimension from source filename
                    source_dim = int(''.join(c for c in source_name if c.isdigit()))
                    if source_dim > target_dim:
                        return source_name
        
        return None
    
    @staticmethod
    def _extract_and_save(
        source_path: Path,
        target_path: Path,
        target_name: str,
        target_dimension: int
    ) -> bool:
        """Extract nodes from source and save to target file."""
        try:
            with open(source_path, 'r') as f:
                lines = f.readlines()
            
            # Parse the source file to find NODE_COORD_SECTION
            node_section_start = None
            name = None
            comment = None
            edge_weight_type = "EUC_2D"
            
            for i, line in enumerate(lines):
                line = line.strip()
                if line.startswith('NAME'):
                    name = line.split(':')[1].strip() if ':' in line else target_name
                elif line.startswith('COMMENT'):
                    comment = line.split(':')[1].strip() if ':' in line else ""
                elif line.startswith('EDGE_WEIGHT_TYPE'):
                    edge_weight_type = line.split(':')[1].strip() if ':' in line else "EUC_2D"
                elif line == 'NODE_COORD_SECTION':
                    node_section_start = i + 1
                    break
            
            if node_section_start is None:
                print("Could not find NODE_COORD_SECTION in source file")
                return False
            
            # Extract nodes
            nodes = []
            for i in range(node_section_start, len(lines)):
                line = lines[i].strip()
                if not line or line.startswith('EOF'):
                    break
                parts = line.split()
                if len(parts) >= 3:
                    nodes.append(line)
            
            if len(nodes) < target_dimension:
                print(f"Source file has only {len(nodes)} nodes, need {target_dimension}")
                return False
            
            # Take first target_dimension nodes
            selected_nodes = nodes[:target_dimension]
            
            # Write target file
            with open(target_path, 'w') as f:
                f.write(f"NAME : {target_name}\n")
                f.write(f"COMMENT : Subset of {len(nodes)}-city problem\n")
                f.write(f"TYPE : TSP\n")
                f.write(f"DIMENSION : {target_dimension}\n")
                f.write(f"EDGE_WEIGHT_TYPE : {edge_weight_type}\n")
                f.write("NODE_COORD_SECTION\n")
                
                for i, node in enumerate(selected_nodes, 1):
                    parts = node.split()
                    # Rewrite with sequential node ids
                    x, y = parts[1], parts[2]
                    f.write(f"{i} {x} {y}\n")
                
                f.write("EOF\n")
            
            print(f"Created {target_path} with {target_dimension} nodes")
            return True
        
        except Exception as e:
            print(f"Error creating subset: {e}")
            return False
