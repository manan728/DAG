from typing import List, Dict, Set, Deque
from collections import deque
from models import Component

class DAG:
    def __init__(self, components: List[Component]):
        self.components = {comp.id: comp for comp in components}
        self.graph: Dict[str, List[str]] = {}
        self.in_degree: Dict[str, int] = {}
        
        # Build graph structure (reverse dependencies for BFS)
        for component in components:
            self.in_degree[component.id] = 0
            self.graph[component.id] = []
        
        # Build adjacency list - component depends on dependencies
        # For BFS, we want to traverse from roots (no dependencies) to leaves
        for component in components:
            for dep in component.dependencies:
                if dep in self.graph:
                    self.graph[dep].append(component.id)
                    self.in_degree[component.id] += 1
        
        # Calculate in-degrees
        for component in components:
            if component.id not in self.in_degree:
                self.in_degree[component.id] = 0
    
    def get_roots(self) -> List[str]:
        """Get root nodes (components with no dependencies)"""
        return [node for node, degree in self.in_degree.items() if degree == 0]
    
    def bfs_traversal(self) -> List[List[str]]:
        """
        BFS traversal returning levels (all nodes at same level can be checked in parallel)
        """
        levels: List[List[str]] = []
        queue: Deque[str] = deque()
        in_degree_copy = self.in_degree.copy()
        
        # Start with root nodes
        roots = self.get_roots()
        if not roots:
            # If no roots, all nodes are in a cycle - return all
            return [[node_id for node_id in self.components.keys()]]
        
        for root in roots:
            queue.append(root)
        
        visited: Set[str] = set()
        
        while queue:
            level_size = len(queue)
            current_level: List[str] = []
            
            for _ in range(level_size):
                node = queue.popleft()
                if node in visited:
                    continue
                    
                visited.add(node)
                current_level.append(node)
                
                # Add neighbors with satisfied dependencies
                for neighbor in self.graph.get(node, []):
                    in_degree_copy[neighbor] -= 1
                    if in_degree_copy[neighbor] == 0 and neighbor not in visited:
                        queue.append(neighbor)
            
            if current_level:
                levels.append(current_level)
        
        # Add any unvisited nodes (isolated components)
        remaining = set(self.components.keys()) - visited
        if remaining:
            levels.append(list(remaining))
        
        return levels
    
    def get_all_nodes(self) -> List[str]:
        """Get all node IDs in topological order"""
        levels = self.bfs_traversal()
        return [node for level in levels for node in level]

