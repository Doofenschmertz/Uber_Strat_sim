class Vehicle:
    def __init__(self, vehicle_type, fuel_efficiency, operating_cost_per_mile, capacity=4):
        self.type = vehicle_type
        self.fuel_efficiency = fuel_efficiency
        self.operating_cost = operating_cost_per_mile
        self.capacity = capacity
        
    def calculate_trip_cost(self, distance):
        return distance * self.operating_cost
    
    def calculate_fuel_cost(self, distance, fuel_price=3.50):
        if self.type == 'electric':
            return distance * 0.10
        else:
            gallons_used = distance / self.fuel_efficiency
            return gallons_used * fuel_price

class VehicleFactory:
    @staticmethod
    def create_vehicle(vehicle_type):
        vehicles = {
            'conventional': Vehicle('conventional', 25, 0.20, 4),
            'hybrid': Vehicle('hybrid', 45, 0.15, 4),
            'electric': Vehicle('electric', 100, 0.10, 4)
        }
        return vehicles.get(vehicle_type.lower())
    
    @staticmethod
    def get_all_vehicle_types():
        return ['conventional', 'hybrid', 'electric']
