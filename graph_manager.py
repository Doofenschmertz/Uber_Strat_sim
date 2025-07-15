import networkx as nx
import random
import numpy as np

class GraphManager:
    def __init__(self):
        self.graph = nx.Graph()  # Undirected graph for two-way streets
        self.districts = {}
        
    def create_random_graph(self, min_nodes=95, max_nodes=100):
        """Create a random connected graph with clustering strategy"""
        num_nodes = random.randint(min_nodes, max_nodes)
        
        # Clear any existing graph
        self.graph.clear()
        
        # Add nodes
        for i in range(1, num_nodes + 1):
            self.graph.add_node(i)
        
        # Create clusters for better visualization
        self._create_node_clusters(num_nodes)
        
        # Ensure graph is connected by creating a spanning tree first
        nodes = list(self.graph.nodes())
        random.shuffle(nodes)
        
        # Create minimum spanning tree to ensure connectivity
        # for i in range(len(nodes) - 1):
        #     distance = round(random.uniform(1.0, 5.0), 2)
        #     self.graph.add_edge(nodes[i], nodes[i + 1], distance=distance)
        
        # Add intra-cluster edges (dense within clusters)
        self._add_intra_cluster_edges()
        
        # Add limited inter-cluster edges
        self._add_inter_cluster_edges()
        
        print(f"✅ Created clustered random graph with {len(self.graph.nodes())} nodes")
        print(f"🏙️ Districts: {list(self.districts.keys())}")
        
        return self.graph
    
    def _create_node_clusters(self, num_nodes):
        """Create district clusters for visualization"""
        # Distribute nodes across 5 districts
        nodes = list(range(1, num_nodes + 1))
        random.shuffle(nodes)
        
        # Define cluster sizes
        cluster_sizes = [
            int(num_nodes * 0.15),  # Island_City: 15%
            int(num_nodes * 0.25),  # South_Mumbai: 25%
            int(num_nodes * 0.20),  # Central_Mumbai: 20%
            int(num_nodes * 0.25),  # Western_Suburbs: 25%
            int(num_nodes * 0.15)   # Eastern_Suburbs: 15%
        ]
        
        # Adjust last cluster to account for rounding
        cluster_sizes[-1] = num_nodes - sum(cluster_sizes[:-1])
        
        district_names = ["Island_City", "South_Mumbai", "Central_Mumbai", 
                         "Western_Suburbs", "Eastern_Suburbs"]
        
        self.districts = {}
        start_idx = 0
        
        for i, (district, size) in enumerate(zip(district_names, cluster_sizes)):
            end_idx = start_idx + size
            self.districts[district] = nodes[start_idx:end_idx]
            start_idx = end_idx
        
        # Set hotspot nodes (useful for visualization)
        hotspot_districts = ["South_Mumbai", "Western_Suburbs"]
        self.hotspot_nodes = set()
        for district in hotspot_districts:
            self.hotspot_nodes.update(self.districts[district][:5])  # First 5 nodes of each district
    
    def _add_intra_cluster_edges(self):
        """Add dense connections within each cluster"""
        for district, nodes in self.districts.items():
            # Add more connections within each cluster
            for node in nodes:
                current_edges = len(list(self.graph.neighbors(node)))
                max_additional = random.randint(1, 4 - current_edges) if current_edges < 4 else 0
                
                for _ in range(max_additional):
                    # Find nodes in same cluster not already connected
                    possible_targets = [n for n in nodes if n != node and not self.graph.has_edge(node, n)]
                    if possible_targets:
                        target = random.choice(possible_targets)
                        # Shorter distances within clusters
                        distance = round(random.uniform(1.0, 3.0), 2)
                        self.graph.add_edge(node, target, distance=distance)
    
    def _add_inter_cluster_edges(self):
        """Add 1-2 connections between each pair of clusters"""
        from itertools import combinations
        
        district_names = list(self.districts.keys())
        
        # Generate all possible pairs of districts
        all_district_pairs = list(combinations(district_names, 2))
        
        for district1, district2 in all_district_pairs:
            if district1 in self.districts and district2 in self.districts:
                # Add 1-2 connections between these districts
                num_connections = random.randint(0, 2)
                
                connections_added = 0
                max_attempts = 10  # Prevent infinite loops
                attempts = 0
                
                while connections_added < num_connections and attempts < max_attempts:
                    node1 = random.choice(self.districts[district1])
                    node2 = random.choice(self.districts[district2])
                    
                    if not self.graph.has_edge(node1, node2):
                        # Longer distances between clusters
                        distance = round(random.uniform(8.0, 15.0), 2)
                        self.graph.add_edge(node1, node2, distance=distance)
                        connections_added += 1
                    
                    attempts += 1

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
    
    def get_node_district(self, node):
        """Get the district for a given node"""
        for district, nodes in self.districts.items():
            if node in nodes:
                return district
        return "Unknown"
    
    def get_district_nodes(self, district):
        """Get all nodes in a specific district"""
        return self.districts.get(district, [])
    
    def print_graph_info(self):
        """Print basic graph information"""
        print(f"📊 Clustered Random Graph Summary:")
        print(f"   Total nodes: {len(self.graph.nodes())}")
        print(f"   Total edges: {len(self.graph.edges())}")
        print(f"   Districts: {len(self.districts)}")
        print(f"   Average connections per node: {2 * len(self.graph.edges()) / len(self.graph.nodes()):.1f}")
        
        if self.districts:
            print("   District breakdown:")
            for district, nodes in self.districts.items():
                print(f"     {district}: {len(nodes)} nodes")
