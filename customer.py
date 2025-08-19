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
        self.simulated_time_created = 0
        self.last_migration_time = 0
        self.is_active = True
        

        self._create_hotspot_cluster()
    
    def _create_hotspot_cluster(self):
        import networkx as nx
        
        district_nodes = self.graph_manager.get_district_nodes(self.district)
        if not district_nodes:
            return
        

        self.center_node = random.choice(district_nodes)
        self.current_nodes = {self.center_node}
        

        graph = self.graph_manager.graph
        for neighbor in graph.neighbors(self.center_node):
            if neighbor in district_nodes:
                self.current_nodes.add(neighbor)
        

        while len(self.current_nodes) < 3 and len(self.current_nodes) < len(district_nodes):
            available_nodes = [n for n in district_nodes if n not in self.current_nodes]
            if available_nodes:
                try:
                    closest_node = min(available_nodes, 
                                    key=lambda n: nx.shortest_path_length(
                                        self.graph_manager.graph, self.center_node, n, weight='distance'))
                    self.current_nodes.add(closest_node)
                except nx.NetworkXNoPath:
                    closest_node = random.choice(available_nodes)
                    self.current_nodes.add(closest_node)
        
        print(f"🔥 {self.name} hotspot created in {self.district.replace('_', ' ')} around Node {self.center_node}")
        print(f"   Hotspot nodes: {sorted(list(self.current_nodes))}")

    
    def should_migrate(self, current_simulated_minutes):
        time_since_migration = current_simulated_minutes - self.last_migration_time
        return time_since_migration >= self.duration_minutes
    
    def migrate(self, current_simulated_minutes):
        if not self.should_migrate(current_simulated_minutes):
            return False
        
        old_center = self.center_node
        old_nodes = self.current_nodes.copy()
        

        self._create_hotspot_cluster()
        

        self.last_migration_time = current_simulated_minutes
        
        print(f"📍 {self.name} migrated from Node {old_center} to Node {self.center_node}")
        print(f"   Time: {current_simulated_minutes} minutes | Old: {sorted(list(old_nodes))} | New: {sorted(list(self.current_nodes))}")
        
        return True
    
    def get_demand_multiplier(self):
        return 2.5 if self.is_active else 1.0
    
    def deactivate(self):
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
        base_fare = 25.00
        per_km_rate = 15.00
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
        self.current_simulated_minutes = 0
        self.simulation_start_time = datetime(2025, 1, 1, 0, 0)
        

        self._initialize_migrating_hotspots()
    
    def _initialize_migrating_hotspots(self):
        districts = ['South_Mumbai', 'Western_Suburbs', 'Central_Mumbai', 'Island_City', 'Eastern_Suburbs']
        
        for district in districts:
            hotspot = MigratingHotspot(
                name=f"{district.replace('_', ' ')} Business",
                district=district,
                graph_manager=self.graph_manager,
                duration_minutes=90
            )
            self.migrating_hotspots.append(hotspot)
    
    def get_current_hour_demand(self):
        current_sim_time = self.simulation_start_time + timedelta(minutes=self.current_simulated_minutes)
        hour = current_sim_time.hour
        return HOURLY_DEMAND[hour]
    
    def should_spawn_customer(self, base_spawn_rate=0.7):
        demand_multiplier = self.get_current_hour_demand()
        adjusted_spawn_rate = base_spawn_rate * demand_multiplier
        return random.random() < adjusted_spawn_rate
    
    def tick(self, minutes_elapsed):
        self.current_simulated_minutes += minutes_elapsed
        

        migrations_occurred = False
        for hotspot in self.migrating_hotspots:
            if hotspot.migrate(self.current_simulated_minutes):
                migrations_occurred = True
                

        if migrations_occurred:
            self._update_hotspot_nodes()
            

        current_sim_time = self.simulation_start_time + timedelta(minutes=self.current_simulated_minutes)
        demand = self.get_current_hour_demand()
        print(f"⏰ Simulated time: {current_sim_time.strftime('%H:%M')} | Demand: {demand:.2f}")

    def _update_hotspot_nodes(self):
        all_hotspot_nodes = set()
        for hotspot in self.migrating_hotspots:
            all_hotspot_nodes.update(hotspot.current_nodes)
        

        self.graph_manager.hotspot_nodes = all_hotspot_nodes
    
    def generate_customer(self):
        if not self.should_spawn_customer():
            return None
        
        self.customer_counter += 1
        

        pickup_location = self._get_weighted_pickup_location()
        

        all_nodes = list(self.graph_manager.graph.nodes())
        destination = random.choice([n for n in all_nodes if n != pickup_location])
        
        customer = Customer(
            customer_id=self.customer_counter,
            pickup_location=pickup_location,
            destination=destination
        )
        
        return customer
    
    def _get_weighted_pickup_location(self):
        all_nodes = list(self.graph_manager.graph.nodes())
        

        active_hotspots = [h for h in self.migrating_hotspots if h.is_active]
        
        if not active_hotspots or random.random() > 0.85:
            return random.choice(all_nodes)
        

        hotspot = random.choice(active_hotspots)
        return random.choice(list(hotspot.current_nodes))



class Hotspot:
    def __init__(self, name, nodes, start_hour, end_hour, demand_multiplier):
        self.name = name
        self.nodes = nodes
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.demand_multiplier = demand_multiplier
        self.current_time_minutes = 0
        
    def is_active(self, current_hour):
        if self.start_hour <= self.end_hour:
            return self.start_hour <= current_hour <= self.end_hour
        else:
            return current_hour >= self.start_hour or current_hour <= self.end_hour
    
    def get_demand_multiplier(self, current_hour):
        return self.demand_multiplier if self.is_active(current_hour) else 1.0
    
    def tick(self, minutes_elapsed):
        self.current_time_minutes += minutes_elapsed
