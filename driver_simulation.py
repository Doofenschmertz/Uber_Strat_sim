import time
import matplotlib.pyplot as plt
import networkx as nx
from collections import deque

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
        
    def setup_visualization(self):
        """Initialize visualization"""
        if not self.initialized:
            plt.ion()
            self.fig, self.ax = plt.subplots(figsize=(10, 6))
            
            G = self.graph_manager.graph
            try:
                self.pos = nx.kamada_kawai_layout(G, weight='distance', scale=15, center=(0, 0))
                print("Using Kamada-Kawai layout with smaller window")
            except Exception as e:
                print(f"Kamada-Kawai failed ({e}), using spring layout")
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
        """Process pending customer assignments"""
        assignments_made = 0
        processed_customers = []
        
        while self.pending_assignments and assignments_made < len(self.driver_manager.drivers):
            customer = self.pending_assignments.popleft()
            closest_driver = self.driver_manager.get_closest_available_driver(customer.pickup_location)
            
            if closest_driver and not closest_driver.is_moving:
                # Assign customer to driver
                success = closest_driver.start_journey(customer.pickup_location, self.graph_manager, customer)
                if success:
                    print(f"Driver {closest_driver.id} assigned to Customer {customer.id}")
                    assignments_made += 1
                else:
                    # Re-queue if assignment failed
                    processed_customers.append(customer)
            else:
                # Re-queue if no driver available or driver is busy
                processed_customers.append(customer)
        
        # Re-add unprocessed customers to queue
        for customer in processed_customers:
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
    
    def draw_current_state(self, title_suffix=""):
        """Draw current state with all active drivers"""
        if not self.initialized:
            self.setup_visualization()
            
        self.ax.clear()
        G = self.graph_manager.graph
        
        # Draw all nodes
        nx.draw_networkx_nodes(G, self.pos, node_color='lightblue', 
                              node_size=100, alpha=0.6, ax=self.ax)
        
        # Draw drivers with status-based colors
        driver_colors = ['red', 'blue', 'darkgreen', 'orange', 'brown', 'pink', 'gray']
        
        for i, driver in enumerate(self.driver_manager.drivers):
            color = driver_colors[i % len(driver_colors)]
            if driver.status == 'with_customer':
                color = 'purple'
            elif driver.is_custom:
                color = 'red'
            
            # Add movement indicator for moving drivers
            size = 350 if driver.is_moving else 300
            alpha = 1.0 if driver.is_moving else 0.9
            
            nx.draw_networkx_nodes(G, self.pos, nodelist=[driver.current_position], 
                                  node_color=color, node_size=size, alpha=alpha, ax=self.ax)
        
        # Draw waiting customers
        waiting_customers = [c for c in self.active_customers if c.status == 'waiting']
        if waiting_customers:
            customer_nodes = [c.pickup_location for c in waiting_customers]
            nx.draw_networkx_nodes(G, self.pos, nodelist=customer_nodes, 
                                  node_color='green', node_size=200, alpha=0.8, ax=self.ax)
        
        # Draw destinations
        picked_up_customers = [c for c in self.active_customers if c.status == 'picked_up']
        if picked_up_customers:
            destination_nodes = [c.destination for c in picked_up_customers]
            nx.draw_networkx_nodes(G, self.pos, nodelist=destination_nodes, 
                                  node_color='orange', node_size=200, alpha=0.8, ax=self.ax)
        
        # Draw edges
        nx.draw_networkx_edges(G, self.pos, alpha=0.3, width=0.5, ax=self.ax)
        
        # Add labels
        labels = {}
        for driver in self.driver_manager.drivers:
            status_indicator = "→" if driver.is_moving else ""
            labels[driver.current_position] = f"D{driver.id}{status_indicator}"
        
        for customer in waiting_customers:
            labels[customer.pickup_location] = f"C{customer.id}"
        
        for customer in picked_up_customers:
            labels[customer.destination] = f"T{customer.id}"
        
        nx.draw_networkx_labels(G, self.pos, labels, font_size=8, font_weight='bold', ax=self.ax)
        
        # Create legend
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='purple', markersize=10, label='Driver (With Customer)'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='Custom Driver'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', markersize=10, label='Standard Driver'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='green', markersize=10, label='Customer (Waiting)'),
            plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='orange', markersize=10, label='Destination')
        ]
        self.ax.legend(handles=legend_elements, loc='upper right')
        
        # Title with concurrent activity info
        moving_count = sum(1 for d in self.driver_manager.drivers if d.is_moving)
        idle_count = len(self.driver_manager.get_idle_drivers())
        
        title = f"Concurrent Multi-Driver Simulation - {len(self.driver_manager.drivers)} Drivers"
        title += f" (Moving: {moving_count}, Idle: {idle_count})"
        if title_suffix:
            title += f" | {title_suffix}"
        title += f" | Speed: {self.speed}s"
        
        self.ax.set_title(title, fontsize=14, fontweight='bold')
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
