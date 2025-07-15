import random
from vehicle_models import VehicleFactory
from driver_simulation import Driver
from driver_strategies import assign_customer_to_driver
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
        """Find the closest idle driver to a customer (legacy method)"""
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
    
    def get_best_driver_for_customer(self, customer, available_drivers):
        """
        NEW: Get the best driver for a customer based on driver strategies
        Instead of finding closest driver to customer, find best customer for each driver
        """
        best_driver = None
        best_score = float('-inf')
        
        for driver in available_drivers:
            if driver.status != 'idle':
                continue
                
            # Calculate score based on driver's strategy
            score = self._calculate_driver_score(driver, customer)
            
            if score > best_score:
                best_score = score
                best_driver = driver
        
        return best_driver
    
    def _calculate_driver_score(self, driver, customer):
        """Calculate how much a driver 'wants' this customer based on their strategy"""
        try:
            if driver.strategy == 'shortest_path':
                # Higher score for shorter distances (negative distance for max comparison)
                _, distance = self.graph_manager.get_shortest_path(
                    driver.current_position, customer.pickup_location
                )
                return -distance
                
            elif driver.strategy == 'most_profitable':
                # Calculate profit for this customer
                pickup_path, pickup_distance = self.graph_manager.get_shortest_path(
                    driver.current_position, customer.pickup_location
                )
                delivery_path, delivery_distance = self.graph_manager.get_shortest_path(
                    customer.pickup_location, customer.destination
                )
                total_distance = pickup_distance + delivery_distance
                fuel_cost = driver.vehicle.calculate_fuel_cost(total_distance)
                profit = customer.trip_earnings - fuel_cost
                return profit
                
            elif driver.strategy == 'fastest_route':
                # Higher score for faster trips (negative time)
                pickup_path, pickup_distance = self.graph_manager.get_shortest_path(
                    driver.current_position, customer.pickup_location
                )
                delivery_path, delivery_distance = self.graph_manager.get_shortest_path(
                    customer.pickup_location, customer.destination
                )
                total_distance = pickup_distance + delivery_distance
                total_time = total_distance / 30  # 30 km/h average speed
                return -total_time
                
        except Exception as e:
            print(f"Error calculating score for driver {driver.id}: {e}")
            return float('-inf')
        
        return 0
    
    def assign_customers_to_drivers(self, available_customers):
        """
        NEW: Assign customers to drivers based on their individual strategies
        Returns a dictionary mapping driver_id to assigned customer
        """
        assignments = {}
        remaining_customers = available_customers.copy()
        idle_drivers = [d for d in self.drivers if d.status == 'idle']
        
        # For each customer, find the best driver
        for customer in available_customers:
            if not idle_drivers:
                break
                
            best_driver = self.get_best_driver_for_customer(customer, idle_drivers)
            
            if best_driver:
                assignments[best_driver.id] = customer
                remaining_customers.remove(customer)
                idle_drivers.remove(best_driver)
        
        return assignments
    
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
