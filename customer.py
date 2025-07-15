import random
import time
from datetime import datetime, timedelta

HOURLY_DEMAND = [
    0.2, 0.2, 0.2, 0.25,
    0.35, 0.60, 0.85, 1.00,
    1.40, 1.60, 1.30, 1.10,
    1.00, 1.00, 1.15, 1.50,
    2.20, 2.60, 2.30, 1.90,
    1.40, 1.00, 0.70, 0.40
]

class MigratingHotspot:
    def __init__(self, name, district, graph_manager, duration_minutes=30):
        self.name = name
        self.district = district
        self.graph_manager = graph_manager
        self.duration_minutes = duration_minutes
        self.current_nodes = set()
        self.center_node = None
        self.simulated_time_created = 0  # Track simulated minutes
        self.last_migration_time = 0     # Track simulated minutes (NOT datetime)
        self.is_active = True
        
        # Initialize first hotspot location
        self._create_hotspot_cluster()
    
    def _create_hotspot_cluster(self):
        """Create a hotspot cluster around a random node in the district"""
        import networkx as nx  # Add this import
        
        district_nodes = self.graph_manager.get_district_nodes(self.district)
        if not district_nodes:
            return
        
        # Select random center node
        self.center_node = random.choice(district_nodes)
        self.current_nodes = {self.center_node}
        
        # Add neighbors within the same district
        graph = self.graph_manager.graph
        for neighbor in graph.neighbors(self.center_node):
            if neighbor in district_nodes:
                self.current_nodes.add(neighbor)
        
        # If cluster is too small, add more nodes from the district
        while len(self.current_nodes) < 3 and len(self.current_nodes) < len(district_nodes):
            available_nodes = [n for n in district_nodes if n not in self.current_nodes]
            if available_nodes:
                # FIXED: Use nx.shortest_path_length instead of graph method
                try:
                    closest_node = min(available_nodes, 
                                    key=lambda n: nx.shortest_path_length(
                                        self.graph_manager.graph, self.center_node, n, weight='distance'))
                    self.current_nodes.add(closest_node)
                except nx.NetworkXNoPath:
                    # If no path exists, just pick a random node
                    closest_node = random.choice(available_nodes)
                    self.current_nodes.add(closest_node)
        
        print(f"🔥 {self.name} hotspot created in {self.district.replace('_', ' ')} around Node {self.center_node}")
        print(f"   Hotspot nodes: {sorted(list(self.current_nodes))}")

    
    def should_migrate(self, current_simulated_minutes):
        """Check if hotspot should migrate based on simulated time"""
        time_since_migration = current_simulated_minutes - self.last_migration_time
        return time_since_migration >= self.duration_minutes
    
    def migrate(self, current_simulated_minutes):
        """Migrate hotspot to a new location within the same district"""
        if not self.should_migrate(current_simulated_minutes):
            return False
        
        old_center = self.center_node
        old_nodes = self.current_nodes.copy()
        
        # Create new hotspot cluster
        self._create_hotspot_cluster()
        
        # Update migration time with simulated time
        self.last_migration_time = current_simulated_minutes
        
        print(f"📍 {self.name} migrated from Node {old_center} to Node {self.center_node}")
        print(f"   Time: {current_simulated_minutes} minutes | Old: {sorted(list(old_nodes))} | New: {sorted(list(self.current_nodes))}")
        
        return True
    
    def get_demand_multiplier(self):
        """Get demand multiplier based on hotspot activity"""
        return 2.5 if self.is_active else 1.0
    
    def deactivate(self):
        """Deactivate the hotspot"""
        self.is_active = False
        print(f"🔥 {self.name} hotspot deactivated")


class Customer:
    def __init__(self, customer_id, pickup_location, destination):
        self.id = customer_id
        self.pickup_location = pickup_location
        self.destination = destination
        self.status = 'waiting'
        self.trip_earnings = 0
        self.trip_costs = 0
        self.assigned_driver = None

    def calculate_trip_value(self, distance):
        base_fare = 25.00  # Base fare in rupees
        per_km_rate = 15.00  # Rate per kilometer in rupees
        self.trip_earnings = base_fare + (distance * per_km_rate)
        return self.trip_earnings

    def __str__(self):
        return f"Customer {self.id}: {self.pickup_location} -> {self.destination} ({self.status}) [₹{self.trip_earnings:.2f}]"


class CustomerManager:
    def __init__(self, graph_manager):
        self.graph_manager = graph_manager
        self.customer_counter = 0
        self.hotspots = []
        self.migrating_hotspots = []
        self.current_simulated_minutes = 0  # Track simulated time
        self.simulation_start_time = datetime(2025, 1, 1, 0, 0)  # Track simulated datetime
        
        # Initialize migrating hotspots
        self._initialize_migrating_hotspots()
    
    def _initialize_migrating_hotspots(self):
        """Initialize dynamic migrating hotspots"""
        # Create hotspots for different districts
        districts = ['South_Mumbai', 'Western_Suburbs', 'Central_Mumbai', 'Island_City', 'Eastern_Suburbs']
        
        for district in districts:
            hotspot = MigratingHotspot(
                name=f"{district.replace('_', ' ')} Business",
                district=district,
                graph_manager=self.graph_manager,
                duration_minutes=90  # Reduced for testing - change to 30 for normal operation
            )
            self.migrating_hotspots.append(hotspot)
    
    def get_current_hour_demand(self):
        """Get demand multiplier for current simulated hour"""
        # Calculate current hour in simulation
        current_sim_time = self.simulation_start_time + timedelta(minutes=self.current_simulated_minutes)
        hour = current_sim_time.hour
        return HOURLY_DEMAND[hour]
    
    def should_spawn_customer(self, base_spawn_rate=0.7):
        """Determine if customer should spawn based on hourly demand"""
        demand_multiplier = self.get_current_hour_demand()
        adjusted_spawn_rate = base_spawn_rate * demand_multiplier
        return random.random() < adjusted_spawn_rate
    
    def tick(self, minutes_elapsed):
        """Update customer manager state with simulated time"""
        self.current_simulated_minutes += minutes_elapsed
        
        # Check for hotspot migrations with simulated time
        migrations_occurred = False
        for hotspot in self.migrating_hotspots:
            if hotspot.migrate(self.current_simulated_minutes):
                migrations_occurred = True
                
        # Update visualization if any migrations occurred
        if migrations_occurred:
            self._update_hotspot_nodes()
            
        # Show current time and demand
        current_sim_time = self.simulation_start_time + timedelta(minutes=self.current_simulated_minutes)
        demand = self.get_current_hour_demand()
        print(f"⏰ Simulated time: {current_sim_time.strftime('%H:%M')} | Demand: {demand:.2f}")

    def _update_hotspot_nodes(self):
        """Update the graph manager's hotspot nodes for visualization"""
        all_hotspot_nodes = set()
        for hotspot in self.migrating_hotspots:
            all_hotspot_nodes.update(hotspot.current_nodes)
        
        # Update graph manager's hotspot nodes
        self.graph_manager.hotspot_nodes = all_hotspot_nodes
    
    def generate_customer(self):
        """Generate a customer with time-based and hotspot-aware weighting"""
        # Check if we should spawn based on hourly demand
        if not self.should_spawn_customer():
            return None
        
        self.customer_counter += 1
        
        # Determine pickup location with hotspot weighting
        pickup_location = self._get_weighted_pickup_location()
        
        # Generate destination (avoid same as pickup)
        all_nodes = list(self.graph_manager.graph.nodes())
        destination = random.choice([n for n in all_nodes if n != pickup_location])
        
        customer = Customer(
            customer_id=self.customer_counter,
            pickup_location=pickup_location,
            destination=destination
        )
        
        return customer
    
    def _get_weighted_pickup_location(self):
        """Get pickup location with dynamic hotspot weighting"""
        all_nodes = list(self.graph_manager.graph.nodes())
        
        # Check if any hotspot is active
        active_hotspots = [h for h in self.migrating_hotspots if h.is_active]
        
        if not active_hotspots or random.random() > 0.85:  # 15% chance for normal spawn
            return random.choice(all_nodes)
        
        # Choose from active hotspots
        hotspot = random.choice(active_hotspots)
        return random.choice(list(hotspot.current_nodes))


# Legacy Hotspot class (kept for backward compatibility if needed)
class Hotspot:
    def __init__(self, name, nodes, start_hour, end_hour, demand_multiplier):
        self.name = name
        self.nodes = nodes
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.demand_multiplier = demand_multiplier
        self.current_time_minutes = 0
        
    def is_active(self, current_hour):
        """Check if hotspot is active at given hour"""
        if self.start_hour <= self.end_hour:
            return self.start_hour <= current_hour <= self.end_hour
        else:
            # Handle overnight periods (e.g., 22:00 to 02:00)
            return current_hour >= self.start_hour or current_hour <= self.end_hour
    
    def get_demand_multiplier(self, current_hour):
        """Get demand multiplier if hotspot is active"""
        return self.demand_multiplier if self.is_active(current_hour) else 1.0
    
    def tick(self, minutes_elapsed):
        """Update hotspot state"""
        self.current_time_minutes += minutes_elapsed
