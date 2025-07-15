import time
import matplotlib.pyplot as plt
import networkx as nx
from collections import deque

# GENERIC_DRIVER_COLOR = "#1717eb"   # all drivers share this colour
# HOTSPOT_NODE_COLOR   = 'red'   

class Driver:
    def __init__(self, driver_id, starting_position, vehicle, strategy='shortest_path', is_custom=False):
        self.id = driver_id
        self.current_position = starting_position
        self.vehicle = vehicle
        self.strategy = strategy
        self.is_custom = is_custom
        self.status = 'idle'  # idle, moving_to_customer, with_customer
        self.current_customer = None
        self.total_distance = 0
        self.total_earnings = 0
        self.total_costs = 0
        self.completed_trips = 0
        
        # Concurrent operation support
        self.current_path = []
        self.path_index = 0
        self.is_moving = False
        
    def start_journey(self, destination, graph_manager, customer=None):
        """Start a journey to destination"""
        path, distance = graph_manager.get_shortest_path(self.current_position, destination)
        if path:
            self.current_path = path
            self.path_index = 0
            self.is_moving = True
            if customer:
                self.current_customer = customer
                self.status = 'moving_to_customer' if customer.status == 'waiting' else 'with_customer'
        return path is not None
    
    def update_position(self, graph_manager):
        """Update driver position by one step if moving"""
        if not self.is_moving or self.path_index >= len(self.current_path) - 1:
            return False
            
        current_node = self.current_path[self.path_index]
        next_node = self.current_path[self.path_index + 1]
        distance = graph_manager.get_edge_distance(current_node, next_node)
        
        # Move to next node
        self.current_position = next_node
        self.path_index += 1
        self.total_distance += distance
        
        # Calculate costs
        fuel_cost = self.vehicle.calculate_fuel_cost(distance)
        self.total_costs += fuel_cost
        
        # Calculate earnings if customer is in car
        if self.status == 'with_customer':
            earnings = distance * 2.00
            self.total_earnings += earnings
        
        # Check if journey is complete
        if self.path_index >= len(self.current_path) - 1:
            self.is_moving = False
            self.current_path = []
            self.path_index = 0
            
            # CRITICAL FIX: Ensure customer reference is maintained
            if self.current_customer:
                print(f"Driver {self.id} reached destination - Customer status: {self.current_customer.status}")
            
            return True  # Journey complete
        
        return False  # Still moving

        
    def move_to_node(self, next_node, distance):
        """Move driver to next node and update costs"""
        print(f"Driver {self.id} moving from Node {self.current_position} -> Node {next_node} (Distance: {distance:.2f})")
        self.current_position = next_node
        self.total_distance += distance
        
        # Calculate fuel cost for this edge
        fuel_cost = self.vehicle.calculate_fuel_cost(distance)
        self.total_costs += fuel_cost
        print(f"    Fuel cost for this edge: ${fuel_cost:.2f}")
        
        # Earnings are only counted when customer is in car (with_customer)
        if self.status == 'with_customer':
            earnings = distance * 2.00  # $2.00 per mile
            self.total_earnings += earnings
            print(f"    Earnings for this edge: ${earnings:.2f}")
        else:
            print("    No earnings (no customer in car)")
        
    def pickup_customer(self, customer):
        """Pick up a customer"""
        self.current_customer = customer
        self.status = 'with_customer'
        customer.status = 'picked_up'
        customer.assigned_driver = self.id
        print(f"Driver {self.id} picked up Customer {customer.id} at Node {customer.pickup_location}")
        
    def drop_off_customer(self):
        """Drop off current customer and calculate profit"""
        if self.current_customer:
            self.current_customer.status = 'delivered'
            print(f"Driver {self.id} delivered Customer {self.current_customer.id} to Node {self.current_customer.destination}")
            
            # Calculate trip-specific profit
            trip_earnings = self.current_customer.trip_earnings if hasattr(self.current_customer, 'trip_earnings') else 0
            trip_costs = self.current_customer.trip_costs if hasattr(self.current_customer, 'trip_costs') else 0
            trip_profit = trip_earnings - trip_costs
            
            self.current_customer = None
            self.status = 'idle'
            self.completed_trips += 1
            
            # Calculate overall profit
            net_profit = self.total_earnings - self.total_costs
            print(f"    Trip profit: ${trip_profit:.2f}")
            print(f"    Total earnings: ${self.total_earnings:.2f}")
            print(f"    Total costs: ${self.total_costs:.2f}")
            print(f"    Net profit so far: ${net_profit:.2f}")
            
    def get_profit_stats(self):
        """Get detailed profit statistics"""
        net_profit = self.total_earnings - self.total_costs
        profit_per_trip = net_profit / self.completed_trips if self.completed_trips > 0 else 0
        profit_per_mile = net_profit / self.total_distance if self.total_distance > 0 else 0
        
        return {
            'total_earnings': self.total_earnings,
            'total_costs': self.total_costs,
            'net_profit': net_profit,
            'profit_per_trip': profit_per_trip,
            'profit_per_mile': profit_per_mile,
            'completed_trips': self.completed_trips,
            'total_distance': self.total_distance
        }

class ConcurrentDriverVisualization:
    def __init__(self, graph_manager, driver_manager, speed=1.5):
        self.graph_manager = graph_manager
        self.driver_manager = driver_manager
        self.fig = None
        self.ax = None
        self.pos = None
        self.speed = speed
        self.initialized = False
        self.active_customers = []
        self.pending_assignments = deque()  # Queue for customer assignments
    
    def reset_visualization(self):
        """Reset visualization for restart"""
        if self.fig:
            plt.close(self.fig)
        self.fig = None
        self.ax = None
        self.pos = None
        self.initialized = False
        self.active_customers = []
        self.pending_assignments = deque()
        print("Visualization reset for restart")

    def setup_visualization(self):
        """Initialize visualization with clustered random graph layout"""
        if not self.initialized:
            plt.ion()
            self.fig, self.ax = plt.subplots(figsize=(12, 8))
            
            G = self.graph_manager.graph
            
            try:
                # Use district-based positioning for clustered layout
                if hasattr(self.graph_manager, 'districts') and self.graph_manager.districts:
                    # Define positions for each district
                    district_positions = {
                    "Island_City": (0, 0),          # Origin point (southernmost)
                    "South_Mumbai": (-1, 1),        # Southwest of Island City
                    "Central_Mumbai": (0, 4),       # North of South Mumbai, central axis
                    "Western_Suburbs": (-3, 7),     # Northwest along western coast
                    "Eastern_Suburbs": (3, 6)       # Northeast, slightly south of Western Suburbs
                }

                    
                    pos = {}
                    
                    # Position nodes within their districts
                    for district, center in district_positions.items():
                        if district in self.graph_manager.districts:
                            district_nodes = self.graph_manager.districts[district]
                            if district_nodes:
                                subgraph = G.subgraph(district_nodes)
                                if len(district_nodes) > 1:
                                    # Use spring layout centered on district position
                                    sub_pos = nx.spring_layout(subgraph, center=center, scale=1.2, seed=42)
                                else:
                                    sub_pos = {district_nodes[0]: center}
                                pos.update(sub_pos)
                    
                    self.pos = pos
                    print("Using clustered district-based layout")
                    
                else:
                    # Fallback to community detection
                    communities = list(nx.community.greedy_modularity_communities(G))
                    
                    # Create supergraph of communities
                    supergraph = nx.cycle_graph(len(communities))
                    superpos = nx.spring_layout(supergraph, scale=3, seed=42)
                    
                    # Position communities
                    centers = list(superpos.values())
                    pos = {}
                    for center, comm in zip(centers, communities):
                        subgraph = G.subgraph(comm)
                        sub_pos = nx.spring_layout(subgraph, center=center, scale=1.2, seed=42)
                        pos.update(sub_pos)
                    
                    self.pos = pos
                    print("Using community-based clustered layout")
                    
            except Exception as e:
                print(f"Clustered layout failed ({e}), using Kamada-Kawai layout")
                try:
                    self.pos = nx.kamada_kawai_layout(G, weight='distance', scale=15, center=(0, 0))
                except Exception as e2:
                    print(f"Kamada-Kawai failed ({e2}), using spring layout")
                    self.pos = nx.spring_layout(G, weight='distance', k=15, iterations=200, scale=10, seed=42)
            
            self.initialized = True


    def set_speed(self, speed):
        """Update simulation speed"""
        self.speed = speed
    
    def add_customer(self, customer):
        """Add customer and queue for assignment"""
        self.active_customers.append(customer)
        self.pending_assignments.append(customer)
    
    def remove_customer(self, customer):
        """Remove customer from active customers list"""
        if customer in self.active_customers:
            self.active_customers.remove(customer)
    
    def process_assignments(self):
        """Process pending customer assignments using driver strategies"""
        if not self.pending_assignments:
            return
        
        # Get available customers and drivers
        available_customers = list(self.pending_assignments)
        
        # Use strategy-based assignment
        assignments = self.driver_manager.assign_customers_to_drivers(available_customers)
        
        # Process assignments
        for driver_id, customer in assignments.items():
            driver = next((d for d in self.driver_manager.drivers if d.id == driver_id), None)
            
            if driver and not driver.is_moving:
                # Remove from pending assignments
                if customer in self.pending_assignments:
                    self.pending_assignments.remove(customer)
                
                # Assign customer to driver
                success = driver.start_journey(customer.pickup_location, self.graph_manager, customer)
                if success:
                    print(f"Driver {driver.id} ({driver.strategy}) assigned to Customer {customer.id}")
                else:
                    # Re-add to queue if assignment failed
                    self.pending_assignments.append(customer)

    
    def update_all_drivers(self):
        """Update all drivers simultaneously"""
        completed_journeys = []
        completed_trips = 0
        
        for driver in self.driver_manager.drivers:
            if driver.is_moving:
                journey_complete = driver.update_position(self.graph_manager)
                if journey_complete:
                    completed_journeys.append(driver)
        
        # Handle completed journeys
        for driver in completed_journeys:
            if driver.current_customer:
                if driver.current_customer.status == 'waiting':
                    # Just picked up customer
                    driver.pickup_customer(driver.current_customer)
                    # Start journey to destination
                    driver.start_journey(driver.current_customer.destination, self.graph_manager, driver.current_customer)
                else:
                    # Just delivered customer
                    driver.drop_off_customer()
                    self.remove_customer(driver.current_customer)
                    driver.current_customer = None
                    driver.status = 'idle'
                    completed_trips += 1
        
        return completed_trips
    
    def draw_current_state(self, sim_clock: str):
        """Draw current state with cluster outlines, statistics, and simulation time"""
        if not self.initialized:
            self.setup_visualization()
            
        self.ax.clear()
        G = self.graph_manager.graph
        
        # 1. Draw hotspot nodes (highlighted in gold)
        hotspot_nodes = getattr(self.graph_manager, "hotspot_nodes", set())
        normal_nodes = [n for n in G.nodes() if n not in hotspot_nodes]
        
        if normal_nodes:
            nx.draw_networkx_nodes(G, self.pos, nodelist=normal_nodes,
                                node_color='lightblue', node_size=90,
                                alpha=0.6, ax=self.ax)
        
        if hotspot_nodes:
            nx.draw_networkx_nodes(G, self.pos, nodelist=list(hotspot_nodes),
                                node_color='red', node_size=120,
                                alpha=0.9, ax=self.ax)
        
        # 2. Draw edges
        nx.draw_networkx_edges(G, self.pos, alpha=0.25, width=0.6, ax=self.ax)
        
        # 3. Draw drivers with generic color (all same color)
        for driver in self.driver_manager.drivers:
            # Add movement indicator for moving drivers
            size = 350 if getattr(driver, 'is_moving', False) else 300
            alpha = 1.0 if getattr(driver, 'is_moving', False) else 0.9
            
            nx.draw_networkx_nodes(G, self.pos, nodelist=[driver.current_position],
                                node_color="#000000", node_size=size,
                                alpha=alpha, ax=self.ax)
        
        # 4. Draw waiting customers
        waiting_customers = [c for c in self.active_customers if c.status == 'waiting']
        if waiting_customers:
            customer_nodes = [c.pickup_location for c in waiting_customers]
            nx.draw_networkx_nodes(G, self.pos, nodelist=customer_nodes,
                                node_color='green', node_size=200, alpha=0.8, ax=self.ax)
        
        # 5. Draw destinations for picked up customers
        picked_up_customers = [c for c in self.active_customers if c.status == 'picked_up']
        if picked_up_customers:
            destination_nodes = [c.destination for c in picked_up_customers]
            nx.draw_networkx_nodes(G, self.pos, nodelist=destination_nodes,
                                node_color='orange', node_size=200, alpha=0.8, ax=self.ax)
        
        # 6. Add labels for drivers and customers
        labels = {}
        for driver in self.driver_manager.drivers:
            status_indicator = "→" if getattr(driver, 'is_moving', False) else ""
            labels[driver.current_position] = f"D{driver.id}{status_indicator}"
        
        for customer in waiting_customers:
            labels[customer.pickup_location] = f"C{customer.id}"
        
        for customer in picked_up_customers:
            labels[customer.destination] = f"T{customer.id}"
        
        nx.draw_networkx_labels(G, self.pos, labels, font_size=8, font_weight='bold', ax=self.ax)
        
        # 7. Create legend with all statistics
        # 7. Create legend with all statistics
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#000000', markersize=10, label='Driver'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='green', markersize=10, label='Customer (Waiting)'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='orange', markersize=10, label='Destination'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='Hotspot Node'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='lightblue', markersize=10, label='Regular Node')
        ]
        self.ax.legend(handles=legend_elements, loc='upper right')

        
        # 8. Title with simulation time and driver statistics
        moving_count = sum(1 for d in self.driver_manager.drivers if getattr(d, 'is_moving', False))
        idle_count = len(self.driver_manager.get_idle_drivers())
        
        title = f"Multi-Driver Simulation - {len(self.driver_manager.drivers)} Drivers"
        title += f" | Moving: {moving_count}, Idle: {idle_count}"
        title += f" | Time: {sim_clock}"
        title += f" | Speed: {self.speed}s"
        
        self.ax.set_title(title, fontsize=13, fontweight='bold')
        self.ax.axis('off')
        plt.draw()
        plt.pause(self.speed)

    
    def simulate_driver_pickup(self, driver, customer):
        """Simulate a specific driver picking up a customer"""
        print(f"\nDriver {driver.id} assigned to Customer {customer.id}")
        print(f"Driver {driver.id} at Node {driver.current_position}")
        print(f"Customer {customer.id} at Node {customer.pickup_location}")
        
        # Find path to customer
        path, total_distance = self.graph_manager.get_shortest_path(
            driver.current_position, customer.pickup_location
        )
        
        if not path:
            print(f"No path found for Driver {driver.id}!")
            return False
        
        print(f"Driver {driver.id} path: {len(path)} nodes, {total_distance:.2f} units")
        
        driver.status = 'moving_to_customer'
        
        # Move step by step
        for i in range(len(path) - 1):
            current_node = path[i]
            next_node = path[i + 1]
            distance = self.graph_manager.get_edge_distance(current_node, next_node)
            
            driver.move_to_node(next_node, distance)
            self.draw_current_state(f"Driver {driver.id} moving to Customer {customer.id}")
        
        # Pick up customer
        driver.pickup_customer(customer)
        self.draw_current_state(f"Driver {driver.id} picked up Customer {customer.id}")
        
        return True
        
    def simulate_driver_delivery(self, driver):
        """Simulate a driver delivering their customer"""
        if not driver.current_customer:
            return False
        
        customer = driver.current_customer
        print(f"\nDriver {driver.id} delivering Customer {customer.id}")
        
        # Find path to destination
        path, total_distance = self.graph_manager.get_shortest_path(
            driver.current_position, customer.destination
        )
        
        if not path:
            print(f"No path to destination for Driver {driver.id}!")
            return False
        
        print(f"Driver {driver.id} delivery path: {len(path)} nodes, {total_distance:.2f} units")
        
        # Move step by step
        for i in range(len(path) - 1):
            current_node = path[i]
            next_node = path[i + 1]
            distance = self.graph_manager.get_edge_distance(current_node, next_node)
            
            driver.move_to_node(next_node, distance)
            self.draw_current_state(f"Driver {driver.id} delivering Customer {customer.id}")
        
        # Drop off customer
        driver.drop_off_customer()
        self.remove_customer(customer)
        self.draw_current_state(f"Driver {driver.id} completed delivery")
        
        return True
    
    def close_visualization(self):
        """Close the visualization window"""
        plt.ioff()
        if self.fig:
            plt.close(self.fig)
