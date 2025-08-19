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
        self.customer_spawn_rate = 2.0
        self.max_waiting_customers = 15
        

        self.initialize_simulation()
        
    def initialize_simulation(self):
        print("\n🌐 Auto-initializing Mumbai Ride-Sharing Simulation...\n")
        

        self.graph_mgr.create_random_graph()
        

        self.customer_mgr = CustomerManager(self.graph_mgr)
        

        self.driver_mgr = DriverManager(self.graph_mgr)
        
        print(f"✅ Simulation initialized with {len(self.graph_mgr.graph.nodes())} nodes")
        print(f"🏙️ Districts: {list(self.graph_mgr.districts.keys())}")
        print(f"🔥 Dynamic hotspots: {len(self.customer_mgr.migrating_hotspots)}")
        

        for hotspot in self.customer_mgr.migrating_hotspots:
            print(f"   {hotspot.name}: Node {hotspot.center_node} with {len(hotspot.current_nodes)} nodes")


    def setup_drivers(self):
        try:
            total_drivers = int(input("Enter total number of drivers (2-10): "))
            if total_drivers < 2 or total_drivers > 10:
                print("Using default: 3 drivers")
                total_drivers = 3
        except ValueError:
            print("Invalid input. Using default: 3 drivers")
            total_drivers = 3
        

        print(f"\nSetting up YOUR custom driver:")
        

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
                district_nodes = self.graph_mgr.get_district_nodes(selected_district)
                custom_position = random.choice(district_nodes)
                district_display = selected_district.replace('_', ' ').title()
                print(f"Selected {district_display} - spawning at Node {custom_position}")
            else:
                selected_district = random.choice(available_districts)
                district_nodes = self.graph_mgr.get_district_nodes(selected_district)
                custom_position = random.choice(district_nodes)
                district_display = selected_district.replace('_', ' ').title()
                print(f"Invalid choice. Using {district_display} - spawning at Node {custom_position}")
        except ValueError:
            selected_district = random.choice(available_districts)
            district_nodes = self.graph_mgr.get_district_nodes(selected_district)
            custom_position = random.choice(district_nodes)
            district_display = selected_district.replace('_', ' ').title()
            print(f"Invalid input. Using {district_display} - spawning at Node {custom_position}")
        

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
        

        custom_driver = self.driver_mgr.add_custom_driver(
            custom_position, custom_vehicle, custom_strategy
        )
        

        standard_count = total_drivers - 1
        self.driver_mgr.add_standard_drivers(standard_count)
        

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
        print(f"\nCurrent pace: {self._get_pace_description()}")
        print("Simulation Pace Options:")
        print("1. Very Fast (Quick animation, frequent customers)")
        print("2. Fast (Moderate animation, regular customers)")
        print("3. Normal (Balanced animation and customer flow)")
        print("4. Slow (Detailed animation, fewer customers)")
        print("5. Very Slow (Step-by-step, sparse customers)")
        

        pace_settings = {
            '1': (0.3, 0.5),
            '2': (0.7, 1.0),
            '3': (1.0, 2.0),
            '4': (1.5, 3.0),
            '5': (2.5, 5.0)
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
        if self.simulation_speed <= 0.5:
            return "Very Fast"
        elif self.simulation_speed <= 1.0:
            return "Fast" if self.simulation_speed < 1.0 else "Normal"
        elif self.simulation_speed <= 2.0:
            return "Slow"
        else:
            return "Very Slow"

    def show_detailed_driver_statistics(self):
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
            

            if stats['total_distance'] > 0:
                fuel_efficiency = stats['total_costs'] / stats['total_distance']
                print(f"  Fuel Cost per Mile: ${fuel_efficiency:.2f}")
        
        print(f"\nSYSTEM TOTALS:")
        print(f"  Total System Profit: ${total_system_profit:.2f}")
        print(f"  Active Drivers: {len(self.driver_mgr.drivers)}")
    
    def run_concurrent_simulation(self):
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
        
        sim_clock = datetime(2025, 1, 1, 0, 0)
        step_minutes = 10
        
        trip_count = 0
        last_customer_spawn = time.time()
        start_time = time.time()
        customers_rejected = 0
        
        try:
            while True:
                current_time = time.time()
                

                if current_time - start_time >= 60.0:
                    print(f"\nSimulation stopped automatically after 5 seconds")
                    break
                

                sim_clock += timedelta(minutes=step_minutes)
                self.customer_mgr.tick(step_minutes)
                

                waiting_customers = [c for c in self.visualization.active_customers if c.status == 'waiting']
                waiting_count = len(waiting_customers)
                

                if current_time - last_customer_spawn >= self.customer_spawn_rate:
                    

                    if waiting_count < self.max_waiting_customers:

                        customer = self.customer_mgr.generate_customer()
                        if customer is not None:
                            self.visualization.add_customer(customer)
                            print(f"Customer {customer.id} spawned at Node {customer.pickup_location} (Time: {sim_clock.strftime('%H:%M')})")
                    else:
                        customers_rejected += 1
                        print(f"Customer spawn blocked - cap reached ({waiting_count}/{self.max_waiting_customers})")
                    
                    last_customer_spawn = current_time
                

                self.visualization.process_assignments()
                completed_trips = self.visualization.update_all_drivers()
                trip_count += completed_trips
                

                self.visualization.draw_current_state(sim_clock.strftime("%H:%M"))
                

                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print(f"\n\nSimulation stopped by user (Ctrl+C)")
        finally:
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
