import random
from datetime import datetime, timedelta

# ──────────────────────────────────────────────────────────
#  NEW: Time-of-day demand curve (24 values, one per hour)
# ──────────────────────────────────────────────────────────
HOURLY_DEMAND = [
    0.2, 0.2, 0.2, 0.25,     # 00-03
    0.35, 0.60, 0.85, 1.00,  # 04-07
    1.40, 1.60, 1.30, 1.10,  # 08-11
    1.00, 1.00, 1.15, 1.50,  # 12-15
    2.20, 2.60, 2.30, 1.90,  # 16-19 (peak around 17-18)
    1.40, 1.00, 0.70, 0.40   # 20-23
]

class Hotspot:
    """Geographical hotspot that boosts demand during a time window."""
    def __init__(self, name, nodes, start_hour, end_hour, multiplier):
        self.name = name
        self.nodes = set(nodes)
        self.start = start_hour
        self.end   = end_hour
        self.mult  = multiplier
    

class Customer:
    def __init__(self, customer_id, pickup_location, destination):
        self.id = customer_id
        self.pickup_location = pickup_location
        self.destination = destination
        self.status = 'waiting'  # waiting, picked_up, delivered
        self.trip_earnings = 0
        self.trip_costs = 0
        self.assigned_driver = None
        
    def calculate_trip_value(self, distance):
        """Calculate the value of this trip based on distance"""
        base_fare = 3.00  # Base fare
        per_mile_rate = 2.00  # Rate per mile
        self.trip_earnings = base_fare + (distance * per_mile_rate)
        return self.trip_earnings
        
    def __str__(self):
        return f"Customer {self.id}: {self.pickup_location} -> {self.destination} ({self.status}) [${self.trip_earnings:.2f}]"


class CustomerManager:
    def __init__(self, graph_manager):
        self.graph_manager   = graph_manager
        self.customers       = []
        self.customer_counter= 1
        self.hotspots        = []          # ← filled from main.py
        self.current_time    = datetime(2025, 1, 1, 0, 0, 0)

    # ──────────────────────────────────────────────────
    #  PUBLIC: advance internal clock (called each loop)
    # ──────────────────────────────────────────────────
    def tick(self, minutes: int = 1):
        self.current_time += timedelta(minutes=minutes)

    # ──────────────────────────────────────────────────
    #  CUSTOMER GENERATION WITH HOTSPOT & TIME WEIGHTS
    # ──────────────────────────────────────────────────
    def generate_customer(self):
        hour          = self.current_time.hour
        base_nodes    = list(self.graph_manager.graph.nodes())
        weights       = []

        for node in base_nodes:
            w = HOURLY_DEMAND[hour]          # global time-of-day factor

            # hotspot boost
            for h in self.hotspots:
                if h.start <= hour <= h.end and node in h.nodes:
                    w *= h.mult
                    break
            weights.append(w)

        pickup = random.choices(base_nodes, weights=weights, k=1)[0]

        # Simple uniform destination different from pickup
        dest_candidates = [n for n in base_nodes if n != pickup]
        destination     = random.choice(dest_candidates)

        customer = Customer(self.customer_counter, pickup, destination)
        _, dist   = self.graph_manager.get_shortest_path(pickup, destination)
        customer.calculate_trip_value(dist)
        self.customers.append(customer)
        self.customer_counter += 1
        return customer