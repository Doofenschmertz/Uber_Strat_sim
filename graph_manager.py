import networkx as nx
import random
import numpy as np

class GraphManager:
    def __init__(self):
        self.graph = nx.Graph()  # Undirected graph for two-way streets
        
    def create_random_graph(self, min_nodes=95, max_nodes=100):
        """Create a random connected graph with specified node range"""
        num_nodes = random.randint(min_nodes, max_nodes)
        
        # Add nodes
        for i in range(1, num_nodes + 1):
            self.graph.add_node(i)
        
        # Ensure graph is connected by creating a spanning tree first
        nodes = list(self.graph.nodes())
        random.shuffle(nodes)
        
        # Create minimum spanning tree to ensure connectivity
        for i in range(len(nodes) - 1):
            distance = round(random.uniform(1.0, 5.0), 2)
            self.graph.add_edge(nodes[i], nodes[i + 1], distance=distance)
        
        # Add additional edges (1-3 per node for better connectivity)
        for node in nodes:
            current_edges = len(list(self.graph.neighbors(node)))
            max_additional = random.randint(0, 3 - current_edges) if current_edges < 3 else 0
            
            for _ in range(max_additional):
                # Find nodes not already connected
                possible_targets = [n for n in nodes if n != node and not self.graph.has_edge(node, n)]
                if possible_targets:
                    target = random.choice(possible_targets)
                    distance = round(random.uniform(1.0, 5.0), 2)
                    self.graph.add_edge(node, target, distance=distance)
    
    def get_shortest_path(self, start, end):
        """Find shortest path using Dijkstra's algorithm"""
        try:
            path = nx.shortest_path(self.graph, start, end, weight='distance')
            total_distance = nx.shortest_path_length(self.graph, start, end, weight='distance')
            return path, total_distance
        except nx.NetworkXNoPath:
            return None, float('inf')
    
    def get_random_node(self):
        """Get a random node from the graph"""
        return random.choice(list(self.graph.nodes()))
    
    def get_edge_distance(self, node1, node2):
        """Get distance between two connected nodes"""
        if self.graph.has_edge(node1, node2):
            return self.graph[node1][node2]['distance']
        return None
    
    def print_graph_info(self):
        """Print basic graph information"""
        print(f"Graph has {len(self.graph.nodes())} nodes and {len(self.graph.edges())} edges")
        print(f"Average connections per node: {2 * len(self.graph.edges()) / len(self.graph.nodes()):.1f}")
        
        # Show sample connections for first few nodes
        print("Sample connections:")
        for node in sorted(list(self.graph.nodes())[:5]):
            neighbors = list(self.graph.neighbors(node))
            print(f"  Node {node}: connected to {len(neighbors)} nodes")
