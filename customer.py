import random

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
        self.graph_manager = graph_manager
        self.customers = []
        self.customer_counter = 1
    
    def generate_random_customer(self):
        """Generate a customer at random location with random destination"""
        pickup = self.graph_manager.get_random_node()
        destination = self.graph_manager.get_random_node()
        
        # Ensure pickup and destination are different
        while destination == pickup:
            destination = self.graph_manager.get_random_node()
        
        customer = Customer(self.customer_counter, pickup, destination)
        
        # Calculate trip distance and value
        try:
            path, distance = self.graph_manager.get_shortest_path(pickup, destination)
            customer.calculate_trip_value(distance)
        except:
            customer.calculate_trip_value(5.0)  # Default distance if path not found
        
        self.customers.append(customer)
        self.customer_counter += 1
        
        return customer
