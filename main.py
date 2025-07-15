from graph_manager import GraphManager
from vehicle_models import VehicleFactory
from customer import CustomerManager
from driver_manager import DriverManager
from driver_simulation import ConcurrentDriverVisualization
import time
import random
from datetime import datetime, timedelta
from collections import deque

class MultiDriverUberSimulation:
    def __init__(self):
        self.graph_mgr = GraphManager()
        self.customer_mgr = None
        self.driver_mgr = None
        self.visualization = None
        self.simulation_speed = 1.0
        self.customer_spawn_rate = 2.0  # Related to simulation speed
        self.max_waiting_customers = 15  # Fixed default
        
        # Auto-initialize simulation
        self.initialize_simulation()
        
    def initialize_simulation(self):
        """Initialize the simulation with random clustered graph and hotspot setup"""
        print("\n🌐 Auto-initializing Mumbai Ride-Sharing Simulation...\n")
        
        # Create random clustered graph
        self.graph_mgr.create_random_graph()
        
        # Set hotspot nodes from the random graph districts
        south_mumbai_nodes = self.graph_mgr.get_district_nodes("South_Mumbai")[:5]
        western_suburbs_nodes = self.graph_mgr.get_district_nodes("Western_Suburbs")[:5]
        
        # Set hotspot nodes for visualization (red highlighting)
        self.graph_mgr.hotspot_nodes = set(south_mumbai_nodes + western_suburbs_nodes)
        
        # Create hotspot objects for time-based demand
        from customer import Hotspot
        
        office_hotspot = Hotspot("Office Hours", south_mumbai_nodes, 8, 11, 2.5)
        evening_hotspot = Hotspot("Evening Rush", western_suburbs_nodes, 17, 20, 3.0)
        
        # Initialize customer manager with hotspots
        self.customer_mgr = CustomerManager(self.graph_mgr)
        self.customer_mgr.hotspots = [office_hotspot, evening_hotspot]
        
        # Initialize driver manager
        self.driver_mgr = DriverManager(self.graph_mgr)
        
        print(f"✅ Simulation initialized with {len(self.graph_mgr.graph.nodes())} nodes")
        print(f"🏙️ Districts: {list(self.graph_mgr.districts.keys())}")
        print(f"🔥 Hotspot nodes: {len(self.graph_mgr.hotspot_nodes)}")

    def setup_drivers(self):
        """Setup custom and standard drivers"""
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
        
        # Custom driver district selection
        available_districts = list(self.graph_mgr.districts.keys())
        print("\nAvailable districts:")
        for i, district in enumerate(available_districts, 1):
            district_display = district.replace('_', ' ').title()
            node_count = len(self.graph_mgr.districts[district])
            print(f"{i}. {district_display} ({node_count} nodes)")
        
        try:
            district_choice = int(input("Select starting district (1-5): "))
            if 1 <= district_choice <= len(available_districts):
                selected_district = available_districts[district_choice - 1]
                # Pick a random node from the selected district
                district_nodes = self.graph_mgr.get_district_nodes(selected_district)
                custom_position = random.choice(district_nodes)
                district_display = selected_district.replace('_', ' ').title()
                print(f"Selected {district_display} - spawning at Node {custom_position}")
            else:
                # Default to random district
                selected_district = random.choice(available_districts)
                district_nodes = self.graph_mgr.get_district_nodes(selected_district)
                custom_position = random.choice(district_nodes)
                district_display = selected_district.replace('_', ' ').title()
                print(f"Invalid choice. Using {district_display} - spawning at Node {custom_position}")
        except ValueError:
            # Default to random district
            selected_district = random.choice(available_districts)
            district_nodes = self.graph_mgr.get_district_nodes(selected_district)
            custom_position = random.choice(district_nodes)
            district_display = selected_district.replace('_', ' ').title()
            print(f"Invalid input. Using {district_display} - spawning at Node {custom_position}")
        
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
        print(f"  - 1 Custom driver (ID: {custom_driver.id}) in {district_display} at Node {custom_position}")
        print(f"  - {standard_count} Standard drivers with hybrid vehicles")
        print(f"  - Total: {total_drivers} drivers")

        
    def show_menu(self):
        print("\nConcurrent Multi-Driver Uber Simulation")
        print("=" * 50)
        print("1. Setup Drivers")
        print("2. Set Simulation Pace")
        print("3. Start Simulation")
        print("4. Show Driver Statistics")
        print("5. Exit")
    
    def set_simulation_pace(self):
        """Set both simulation speed and customer spawn rate together"""
        print(f"\nCurrent pace: {self._get_pace_description()}")
        print("Simulation Pace Options:")
        print("1. Very Fast (Quick animation, frequent customers)")
        print("2. Fast (Moderate animation, regular customers)")
        print("3. Normal (Balanced animation and customer flow)")
        print("4. Slow (Detailed animation, fewer customers)")
        print("5. Very Slow (Step-by-step, sparse customers)")
        
        # Define pace settings: (simulation_speed, customer_spawn_rate)
        pace_settings = {
            '1': (0.3, 0.5),   # Very Fast
            '2': (0.7, 1.0),   # Fast
            '3': (1.0, 2.0),   # Normal
            '4': (1.5, 3.0),   # Slow
            '5': (2.5, 5.0)    # Very Slow
        }
        
        choice = input("Select pace (1-5): ")
        
        if choice in pace_settings:
            self.simulation_speed, self.customer_spawn_rate = pace_settings[choice]
            if self.visualization:
                self.visualization.set_speed(self.simulation_speed)
            print(f"Pace set to: {self._get_pace_description()}")
        else:
            print("Invalid choice.")
    
    def _get_pace_description(self):
        """Get description of current pace"""
        if self.simulation_speed <= 0.5:
            return "Very Fast"
        elif self.simulation_speed <= 1.0:
            return "Fast" if self.simulation_speed < 1.0 else "Normal"
        elif self.simulation_speed <= 2.0:
            return "Slow"
        else:
            return "Very Slow"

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
        """Run truly concurrent multi-driver simulation with time-based hotspots"""
        if not self.driver_mgr or not self.visualization:
            print("Please setup drivers first!")
            return
        
        print("\nStarting CONCURRENT multi-driver simulation...")
        print("Multiple drivers can move simultaneously!")
        print("Simulation includes time-based hotspots and realistic demand patterns")
        print("Simulation will stop automatically after 5 seconds")
        print("Press Ctrl+C to stop earlier if needed")
        print(f"Drivers: {len(self.driver_mgr.drivers)}")
        print(f"Pace: {self._get_pace_description()}")
        print(f"Customer cap: {self.max_waiting_customers} waiting customers max")
        
        # Initialize simulation clock and timing
        sim_clock = datetime(2025, 1, 1, 0, 0)  # Start at midnight
        step_minutes = 1  # How much simulated time per loop iteration
        
        trip_count = 0
        last_customer_spawn = time.time()
        start_time = time.time()
        customers_rejected = 0
        
        try:
            while True:
                current_time = time.time()
                
                # Check if 5 seconds have passed
                if current_time - start_time >= 60.0:
                    print(f"\nSimulation stopped automatically after 5 seconds")
                    break
                
                # Advance simulation clock
                sim_clock += timedelta(minutes=step_minutes)
                self.customer_mgr.tick(step_minutes)
                
                # Count current waiting customers
                waiting_customers = [c for c in self.visualization.active_customers if c.status == 'waiting']
                waiting_count = len(waiting_customers)
                
                # Spawn new customer with hotspot-based weighting
                if current_time - last_customer_spawn >= self.customer_spawn_rate:
                    
                    # Check if we're under the customer cap
                    if waiting_count < self.max_waiting_customers:
                        # Use hotspot-aware customer generation
                        customer = self.customer_mgr.generate_customer()
                        self.visualization.add_customer(customer)
                        print(f"Customer {customer.id} spawned at Node {customer.pickup_location} (Time: {sim_clock.strftime('%H:%M')})")
                    else:
                        # Customer cap reached
                        customers_rejected += 1
                        print(f"Customer spawn blocked - cap reached ({waiting_count}/{self.max_waiting_customers})")
                    
                    last_customer_spawn = current_time
                
                # Process assignments and update all drivers SIMULTANEOUSLY
                self.visualization.process_assignments()
                completed_trips = self.visualization.update_all_drivers()
                trip_count += completed_trips
                
                # Update visualization with simulation time
                self.visualization.draw_current_state(sim_clock.strftime("%H:%M"))
                
                # Small delay for smooth animation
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
            print(f"Final simulation time: {sim_clock.strftime('%H:%M')}")
            self.show_detailed_driver_statistics()

    def run(self):
        """Main application loop"""
        while True:
            self.show_menu()
            choice = input("\nEnter choice (1-5): ")
            
            if choice == '1':
                self.setup_drivers()
            elif choice == '2':
                self.set_simulation_pace()
            elif choice == '3':
                self.run_concurrent_simulation()
            elif choice == '4':
                self.show_detailed_driver_statistics()
            elif choice == '5':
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
