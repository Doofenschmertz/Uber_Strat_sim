import random
from vehicle_models import VehicleFactory
from driver_simulation import Driver
import networkx as nx

class DriverManager:
    def __init__(self, graph_manager):
        self.graph_manager = graph_manager
        self.drivers = []
        self.driver_counter = 1
        
    def add_custom_driver(self, starting_position, vehicle_type, strategy):
        """Add user's custom driver"""
        vehicle = VehicleFactory.create_vehicle(vehicle_type)
        driver = Driver(self.driver_counter, starting_position, vehicle, strategy, is_custom=True)
        self.drivers.append(driver)
        self.driver_counter += 1
        return driver
    
    def add_standard_drivers(self, count, default_vehicle='hybrid', default_strategy='shortest_path'):
        """Add standard drivers with default settings"""
        for _ in range(count):
            starting_position = self.graph_manager.get_random_node()
            vehicle = VehicleFactory.create_vehicle(default_vehicle)
            driver = Driver(self.driver_counter, starting_position, vehicle, default_strategy, is_custom=False)
            self.drivers.append(driver)
            self.driver_counter += 1
    
    def get_closest_available_driver(self, customer_location):
        """Find the closest idle driver to a customer"""
        available_drivers = [d for d in self.drivers if d.status == 'idle']
        
        if not available_drivers:
            return None
        
        closest_driver = None
        shortest_distance = float('inf')
        
        for driver in available_drivers:
            try:
                path, distance = self.graph_manager.get_shortest_path(
                    driver.current_position, customer_location
                )
                if distance < shortest_distance:
                    shortest_distance = distance
                    closest_driver = driver
            except:
                continue
        
        return closest_driver
    
    def get_driver_stats(self):
        """Get statistics for all drivers"""
        stats = []
        for driver in self.drivers:
            stats.append({
                'id': driver.id,
                'position': driver.current_position,
                'status': driver.status,
                'trips': driver.completed_trips,
                'distance': driver.total_distance,
                'type': 'Custom' if driver.is_custom else 'Standard',
                'vehicle': driver.vehicle.type,
                'strategy': driver.strategy
            })
        return stats
    
    def get_idle_drivers(self):
        """Get list of idle drivers"""
        return [d for d in self.drivers if d.status == 'idle']
    
    def get_busy_drivers(self):
        """Get list of busy drivers"""
        return [d for d in self.drivers if d.status != 'idle']
