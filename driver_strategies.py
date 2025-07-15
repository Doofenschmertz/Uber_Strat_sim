"""
Driver Strategy Implementations for Mumbai Ride-Sharing Simulation
Contains different algorithms for customer selection based on driver strategy
"""

def shortest_path_strategy(driver, available_customers, graph_manager):
    """
    Strategy: Select the customer with the shortest pickup distance
    Minimizes fuel cost and time to reach customer
    """
    if not available_customers:
        return None
    
    min_distance = float('inf')
    best_customer = None
    
    for customer in available_customers:
        path, distance = graph_manager.get_shortest_path(
            driver.current_position, 
            customer.pickup_location
        )
        if distance < min_distance:
            min_distance = distance
            best_customer = customer
    
    return best_customer


def highest_profit_strategy(driver, available_customers, graph_manager):
    """
    Strategy: Select the customer with the highest profit potential
    Considers total trip earnings minus fuel costs
    """
    if not available_customers:
        return None
    
    max_profit = float('-inf')
    best_customer = None
    
    for customer in available_customers:
        # Calculate pickup distance
        pickup_path, pickup_distance = graph_manager.get_shortest_path(
            driver.current_position, 
            customer.pickup_location
        )
        
        # Calculate delivery distance
        delivery_path, delivery_distance = graph_manager.get_shortest_path(
            customer.pickup_location, 
            customer.destination
        )
        
        # Calculate total costs and profit
        total_distance = pickup_distance + delivery_distance
        fuel_cost = driver.vehicle.calculate_fuel_cost(total_distance)
        profit = customer.trip_earnings - fuel_cost
        
        if profit > max_profit:
            max_profit = profit
            best_customer = customer
    
    return best_customer


def time_efficient_strategy(driver, available_customers, graph_manager):
    """
    Strategy: Select the customer with minimum total trip time
    Optimizes for driver utilization and trip completion rate
    """
    if not available_customers:
        return None
    
    min_time = float('inf')
    best_customer = None
    
    # Assume average speed of 30 km/h in Mumbai traffic
    average_speed_kmh = 30
    
    for customer in available_customers:
        # Calculate pickup distance
        pickup_path, pickup_distance = graph_manager.get_shortest_path(
            driver.current_position, 
            customer.pickup_location
        )
        
        # Calculate delivery distance
        delivery_path, delivery_distance = graph_manager.get_shortest_path(
            customer.pickup_location, 
            customer.destination
        )
        
        # Calculate total time in hours
        total_distance = pickup_distance + delivery_distance
        total_time_hours = total_distance / average_speed_kmh
        
        if total_time_hours < min_time:
            min_time = total_time_hours
            best_customer = customer
    
    return best_customer


def assign_customer_to_driver(driver, available_customers, graph_manager):
    """
    Main assignment function that routes to appropriate strategy
    """
    strategy = driver.strategy
    
    if strategy == 'shortest_path':
        return shortest_path_strategy(driver, available_customers, graph_manager)
    elif strategy == 'most_profitable':
        return highest_profit_strategy(driver, available_customers, graph_manager)
    elif strategy == 'fastest_route':
        return time_efficient_strategy(driver, available_customers, graph_manager)
    else:
        # Default to shortest path if strategy not recognized
        return shortest_path_strategy(driver, available_customers, graph_manager)
