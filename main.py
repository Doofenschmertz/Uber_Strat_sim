from graph_manager import GraphManager
from vehicle_models import VehicleFactory
from customer import CustomerManager
from driver_manager import DriverManager
from driver_simulation import ConcurrentDriverVisualization
import time
import random
from collections import deque

class MultiDriverUberSimulation:
    def __init__(self):
        self.graph_mgr = GraphManager()
        self.customer_mgr = None
        self.driver_mgr = None
        self.visualization = None
        self.simulation_speed = 1.0
        self.customer_spawn_rate = 3.0
        self.max_waiting_customers = 10
        
    def initialize_simulation(self):
        """Initialize the simulation with random graph and entities"""
        print("\nInitializing concurrent simulation with 100 nodes...\n")
        
        # Create random graph with 100 nodes
        self.graph_mgr.create_random_graph()
        self.customer_mgr = CustomerManager(self.graph_mgr)
        self.driver_mgr = DriverManager(self.graph_mgr)
        
        print(f"Random graph with ~100 nodes created!")
        self.graph_mgr.print_graph_info()
        
    def setup_drivers(self):
        """Setup custom and standard drivers"""
        if not self.driver_mgr:
            print("Please initialize simulation first!")
            return
        
        # Get number of drivers
        try:
            total_drivers = int(input("Enter total number of drivers (2-10): "))
            if total_drivers < 2 or total_drivers > 10:
                print("Using default: 3 drivers")
                total_drivers = 3
        except ValueError:
            print("Invalid input. Using default: 3 drivers")
            total_drivers = 3
        
        # Setup custom driver (user's driver)
        print(f"\nSetting up YOUR custom driver:")
        
        # Custom driver position
        print("Available nodes: 1 to ~100")
        try:
            custom_position = int(input("Enter starting position for your driver: "))
            if custom_position not in self.graph_mgr.graph.nodes():
                custom_position = self.graph_mgr.get_random_node()
                print(f"Invalid position. Using random position: {custom_position}")
        except ValueError:
            custom_position = self.graph_mgr.get_random_node()
            print(f"Invalid input. Using random position: {custom_position}")
        
        # Custom driver vehicle
        vehicles = ['conventional', 'hybrid', 'electric']
        print("\nVehicle options:")
        for i, vehicle in enumerate(vehicles, 1):
            print(f"{i}. {vehicle.title()}")
        
        try:
            vehicle_choice = int(input("Select vehicle (1-3): "))
            custom_vehicle = vehicles[vehicle_choice - 1]
        except (ValueError, IndexError):
            custom_vehicle = 'hybrid'
            print("Invalid choice. Using hybrid.")
        
        # Custom driver strategy
        strategies = ['shortest_path', 'fastest_route', 'most_profitable']
        print("\nStrategy options:")
        for i, strategy in enumerate(strategies, 1):
            print(f"{i}. {strategy.replace('_', ' ').title()}")
        
        try:
            strategy_choice = int(input("Select strategy (1-3): "))
            custom_strategy = strategies[strategy_choice - 1]
        except (ValueError, IndexError):
            custom_strategy = 'shortest_path'
            print("Invalid choice. Using shortest path.")
        
        # Add custom driver
        custom_driver = self.driver_mgr.add_custom_driver(
            custom_position, custom_vehicle, custom_strategy
        )
        
        # Add standard drivers
        standard_count = total_drivers - 1
        self.driver_mgr.add_standard_drivers(standard_count)
        
        # Create concurrent visualization
        self.visualization = ConcurrentDriverVisualization(
            self.graph_mgr, self.driver_mgr, self.simulation_speed
        )
        
        print(f"\nDrivers created:")
        print(f"  - 1 Custom driver (ID: {custom_driver.id}) at Node {custom_position}")
        print(f"  - {standard_count} Standard drivers with hybrid vehicles")
        print(f"  - Total: {total_drivers} drivers")
        
    def show_menu(self):
        print("\nConcurrent Multi-Driver Uber Simulation (100 Nodes)")
        print("=" * 60)
        print("1. Initialize Simulation")
        print("2. Setup Drivers")
        print("3. Set Simulation Speed")
        print("4. Set Customer Spawn Rate")
        print("5. Set Customer Cap")
        print("6. Start Concurrent Multi-Driver Simulation")
        print("7. Show Driver Statistics")
        print("8. Exit")
    
    def set_simulation_speed(self):
        """Set simulation speed with ultra-fast option"""
        print(f"\nCurrent speed: {self.simulation_speed}s per step")
        print("1. Ultra Fast (0.1s)")
        print("2. Very Fast (0.5s)")
        print("3. Fast (1.0s)")
        print("4. Normal (1.5s)")
        print("5. Slow (2.5s)")
        
        speeds = {'1': 0.1, '2': 0.5, '3': 1.0, '4': 1.5, '5': 2.5}
        choice = input("Select speed (1-5): ")
        
        if choice in speeds:
            self.simulation_speed = speeds[choice]
            if self.visualization:
                self.visualization.set_speed(self.simulation_speed)
            print(f"Speed set to {self.simulation_speed}s")
        else:
            print("Invalid choice.")
    
    def set_customer_spawn_rate(self):
        """Set customer spawn rate with super fast option"""
        print(f"\nCurrent spawn rate: Every {self.customer_spawn_rate} seconds")
        print("Customer Spawn Rate Options:")
        print("1. Super Fast (0.2s)")
        print("2. Very Fast (0.5s)")
        print("3. Fast (1.0s)")
        print("4. Normal (2.0s)")
        print("5. Slow (5.0s)")
        print("6. Custom rate")
        
        spawn_rates = {
            '1': 0.2,
            '2': 0.5,
            '3': 1.0,
            '4': 2.0,
            '5': 5.0
        }
        
        choice = input("Select spawn rate (1-6): ")
        
        if choice in spawn_rates:
            self.customer_spawn_rate = spawn_rates[choice]
            if choice == '1':
                print(f"Super Fast spawn rate set! {self.customer_spawn_rate} seconds")
            else:
                print(f"Spawn rate set to {self.customer_spawn_rate} seconds")
        elif choice == '6':
            try:
                custom_rate = float(input("Enter custom spawn rate (seconds): "))
                if 0.1 <= custom_rate <= 10.0:
                    self.customer_spawn_rate = custom_rate
                    print(f"Custom spawn rate set to {self.customer_spawn_rate} seconds")
                else:
                    print("Rate must be between 0.1 and 10.0 seconds")
            except ValueError:
                print("Invalid input. Rate unchanged.")
        else:
            print("Invalid choice.")

    def set_customer_cap(self):
        """Set maximum number of waiting customers"""
        print(f"\nCurrent customer cap: {getattr(self, 'max_waiting_customers', 10)}")
        print("Customer Cap Options:")
        print("1. Very Low (3 customers)")
        print("2. Low (5 customers)")
        print("3. Medium (10 customers)")
        print("4. High (15 customers)")
        print("5. Very High (25 customers)")
        print("6. Custom cap")
        
        caps = {
            '1': 3,
            '2': 5,
            '3': 10,
            '4': 15,
            '5': 25
        }
        
        choice = input("Select customer cap (1-6): ")
        
        if choice in caps:
            self.max_waiting_customers = caps[choice]
            print(f"Customer cap set to {self.max_waiting_customers} waiting customers")
        elif choice == '6':
            try:
                custom_cap = int(input("Enter custom customer cap: "))
                if 1 <= custom_cap <= 50:
                    self.max_waiting_customers = custom_cap
                    print(f"Custom customer cap set to {self.max_waiting_customers}")
                else:
                    print("Cap must be between 1 and 50 customers")
            except ValueError:
                print("Invalid input. Cap unchanged.")
        else:
            print("Invalid choice.")
    
    def show_driver_statistics(self):
        """Display basic driver statistics"""
        if not self.driver_mgr:
            print("No drivers to show!")
            return
        
        stats = self.driver_mgr.get_driver_stats()
        print(f"\nDRIVER STATISTICS")
        print("=" * 60)
        
        for stat in stats:
            print(f"Driver {stat['id']} ({stat['type']}):")
            print(f"  Position: Node {stat['position']}")
            print(f"  Status: {stat['status']}")
            print(f"  Vehicle: {stat['vehicle']}")
            print(f"  Strategy: {stat['strategy']}")
            print(f"  Completed Trips: {stat['trips']}")
            print(f"  Total Distance: {stat['distance']:.2f} units")
            print()

    def show_detailed_driver_statistics(self):
        """Display detailed driver statistics including profit analysis"""
        if not self.driver_mgr:
            print("No drivers to show!")
            return
        
        print(f"\nDETAILED DRIVER PROFIT ANALYSIS")
        print("=" * 80)
        
        total_system_profit = 0
        
        for driver in self.driver_mgr.drivers:
            stats = driver.get_profit_stats()
            total_system_profit += stats['net_profit']
            
            print(f"\nDriver {driver.id} ({driver.vehicle.type.title()}) - {'Custom' if driver.is_custom else 'Standard'}:")
            print(f"  Current Position: Node {driver.current_position}")
            print(f"  Status: {driver.status}")
            print(f"  Moving: {'Yes' if getattr(driver, 'is_moving', False) else 'No'}")
            print(f"  Total Distance: {stats['total_distance']:.2f} miles")
            print(f"  Completed Trips: {stats['completed_trips']}")
            print(f"  Total Earnings: ${stats['total_earnings']:.2f}")
            print(f"  Total Costs: ${stats['total_costs']:.2f}")
            print(f"  Net Profit: ${stats['net_profit']:.2f}")
            print(f"  Profit per Trip: ${stats['profit_per_trip']:.2f}")
            print(f"  Profit per Mile: ${stats['profit_per_mile']:.2f}")
            
            # Vehicle efficiency analysis
            if stats['total_distance'] > 0:
                fuel_efficiency = stats['total_costs'] / stats['total_distance']
                print(f"  Fuel Cost per Mile: ${fuel_efficiency:.2f}")
        
        print(f"\nSYSTEM TOTALS:")
        print(f"  Total System Profit: ${total_system_profit:.2f}")
        print(f"  Active Drivers: {len(self.driver_mgr.drivers)}")
    
    def run_concurrent_simulation(self):
        """Run truly concurrent multi-driver simulation"""
        if not self.driver_mgr or not self.visualization:
            print("Please initialize simulation and setup drivers first!")
            return
        
        print("\nStarting CONCURRENT multi-driver simulation...")
        print("Multiple drivers can move simultaneously!")
        print("Simulation will stop automatically after 5 seconds")
        print("Press Ctrl+C to stop earlier if needed")
        print(f"Drivers: {len(self.driver_mgr.drivers)}")
        print(f"Speed: {self.simulation_speed}s per step")
        print(f"Customer spawn rate: Every {self.customer_spawn_rate}s")
        print(f"Customer cap: {self.max_waiting_customers} waiting customers max")
        
        trip_count = 0
        last_customer_spawn = time.time()
        start_time = time.time()
        customers_rejected = 0
        
        try:
            while True:
                current_time = time.time()
                
                # Check if 5 seconds have passed
                if current_time - start_time >= 15.0:
                    print(f"\nSimulation stopped automatically after 5 seconds")
                    break
                
                # Count current waiting customers
                waiting_customers = [c for c in self.visualization.active_customers if c.status == 'waiting']
                waiting_count = len(waiting_customers)
                
                # Spawn new customer if conditions are met
                if current_time - last_customer_spawn >= self.customer_spawn_rate:
                    
                    # Check if we're under the customer cap
                    if waiting_count < self.max_waiting_customers:
                        customer = self.customer_mgr.generate_random_customer()
                        self.visualization.add_customer(customer)
                        print(f"Customer {customer.id} spawned at Node {customer.pickup_location}")
                    else:
                        # Customer cap reached
                        customers_rejected += 1
                        print(f"Customer spawn blocked - cap reached ({waiting_count}/{self.max_waiting_customers})")
                    
                    last_customer_spawn = current_time
                
                # Process assignments and update all drivers SIMULTANEOUSLY
                self.visualization.process_assignments()
                completed_trips = self.visualization.update_all_drivers()
                trip_count += completed_trips
                
                # Update visualization showing concurrent activity
                moving_count = sum(1 for d in self.driver_mgr.drivers if getattr(d, 'is_moving', False))
                self.visualization.draw_current_state(f"Waiting: {waiting_count}/{self.max_waiting_customers} | Moving: {moving_count}")
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print(f"\n\nSimulation stopped by user (Ctrl+C)")
        finally:
            # Final statistics
            waiting_customers = [c for c in self.visualization.active_customers if c.status == 'waiting']
            moving_drivers = sum(1 for d in self.driver_mgr.drivers if getattr(d, 'is_moving', False))
            
            print(f"\nFINAL STATISTICS")
            print(f"Total trips completed: {trip_count}")
            print(f"Customers rejected due to cap: {customers_rejected}")
            print(f"Final waiting customers: {len(waiting_customers)}")
            print(f"Drivers still moving: {moving_drivers}")
            print(f"Simulation duration: {time.time() - start_time:.1f} seconds")
            self.show_detailed_driver_statistics()
    
    def run(self):
        """Main application loop"""
        while True:
            self.show_menu()
            choice = input("\nEnter choice (1-8): ")
            
            if choice == '1':
                self.initialize_simulation()
            elif choice == '2':
                self.setup_drivers()
            elif choice == '3':
                self.set_simulation_speed()
            elif choice == '4':
                self.set_customer_spawn_rate()
            elif choice == '5':
                self.set_customer_cap()
            elif choice == '6':
                self.run_concurrent_simulation()
            elif choice == '7':
                self.show_detailed_driver_statistics()
            elif choice == '8':
                if self.visualization:
                    self.visualization.close_visualization()
                print("Goodbye!")
                break
            else:
                print("Invalid choice.")
            
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    app = MultiDriverUberSimulation()
    app.run()
