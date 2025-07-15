class Vehicle:
    def __init__(self, vehicle_type, fuel_efficiency, operating_cost_per_mile, capacity=4):
        self.type = vehicle_type
        self.fuel_efficiency = fuel_efficiency  # mpg or equivalent
        self.operating_cost = operating_cost_per_mile  # Operating cost per mile (fuel + maintenance)
        self.capacity = capacity
        
    def calculate_trip_cost(self, distance):
        """Calculate total cost for a trip of given distance"""
        return distance * self.operating_cost
    
    def calculate_fuel_cost(self, distance, fuel_price=3.50):
        """Calculate fuel cost for a trip"""
        if self.type == 'electric':
            # For electric, assume cost per mile directly
            return distance * 0.10  # $0.10 per mile electricity cost
        else:
            gallons_used = distance / self.fuel_efficiency
            return gallons_used * fuel_price

class VehicleFactory:
    @staticmethod
    def create_vehicle(vehicle_type):
        vehicles = {
            'conventional': Vehicle('conventional', 25, 0.20, 4),
            'hybrid': Vehicle('hybrid', 45, 0.15, 4),
            'electric': Vehicle('electric', 100, 0.10, 4)  # MPGe for electric
        }
        return vehicles.get(vehicle_type.lower())
    
    @staticmethod
    def get_all_vehicle_types():
        return ['conventional', 'hybrid', 'electric']
