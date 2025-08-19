# Uber Strategy Simulation

A comprehensive multi-driver ride-sharing simulation system that models real-world transportation dynamics with advanced driver strategies, dynamic hotspots, and concurrent operations. This simulation recreates the complexity of urban ride-sharing services like Uber, with a focus on Mumbai's transportation network.

## Project Overview

This simulation system provides a realistic modeling environment for analyzing ride-sharing economics, driver behavior patterns, and urban transportation dynamics. The system features concurrent multi-driver operations, time-based demand patterns, dynamic hotspot migration, and comprehensive profit analysis.

## Core Architecture

### Main Components

**MultiDriverUberSimulation (main.py)**
The central orchestrator that manages the entire simulation lifecycle. It handles user interactions, simulation pacing, driver setup, and real-time statistics. The system automatically initializes with a clustered Mumbai-inspired network and provides interactive controls for customizing simulation parameters.

**GraphManager (graph_manager.py)**
Creates and manages the underlying transportation network using NetworkX. Generates clustered random graphs representing Mumbai's districts (South Mumbai, Western Suburbs, Central Mumbai, Island City, Eastern Suburbs). Each district contains interconnected nodes with realistic distance weights, creating a believable urban transportation network.

**CustomerManager (customer.py)**
Handles customer generation, demand patterns, and dynamic hotspot management. Implements time-based demand fluctuations following realistic hourly patterns, with peak hours showing increased customer spawn rates. Features migrating hotspots that shift location every 90 minutes, simulating real-world demand concentration areas like business districts and entertainment zones.

**DriverManager (driver_manager.py)**
Manages multiple drivers with different strategies and vehicle types. Implements strategy-based customer assignment where each driver evaluates customers according to their individual optimization criteria. Supports both custom user-controlled drivers and standard AI-controlled drivers.

**Driver Simulation System (driver_simulation.py)**
Provides concurrent driver movement, real-time visualization, and comprehensive tracking. All drivers can move simultaneously, creating realistic multi-agent behavior. The visualization system shows driver positions, customer locations, hotspots, and destinations with real-time updates.

**Vehicle Models (vehicle_models.py)**
Implements three vehicle types with distinct economic characteristics:
- Conventional vehicles: 25 MPG efficiency, $0.20 per mile operating cost
- Hybrid vehicles: 45 MPG efficiency, $0.15 per mile operating cost  
- Electric vehicles: 100 MPGe efficiency, $0.10 per mile operating cost

**Driver Strategies (driver_strategies.py)**
Three distinct optimization strategies that drivers can employ:
- Shortest Path: Minimizes travel distance to customers
- Most Profitable: Maximizes profit by considering fuel costs and trip earnings
- Fastest Route: Minimizes total trip time using average speed calculations

## Key Features

### Dynamic Hotspot System
Hotspots represent areas of high customer demand that migrate across the city every 90 minutes. Each district maintains its own hotspot that moves to different node clusters, simulating real-world patterns like business districts during work hours or entertainment areas during evenings.

### Time-Based Demand Patterns
Customer spawn rates follow realistic hourly demand patterns with 24-hour cycles. Early morning hours (2-5 AM) show minimal demand (0.2x multiplier), while peak evening hours (5-7 PM) show maximum demand (2.6x multiplier). This creates natural ebb and flow in simulation activity.

### Concurrent Multi-Driver Operations
All drivers operate simultaneously rather than sequentially. Each driver maintains independent pathfinding, customer assignment, and movement states. This creates realistic scenarios where multiple drivers may compete for the same customers or operate in different areas simultaneously.

### Comprehensive Economic Modeling
The system tracks detailed financial metrics for each driver including total earnings, fuel costs, net profit, profit per trip, and profit per mile. Different vehicle types have distinct cost structures, allowing analysis of vehicle choice impact on profitability.

### Interactive Simulation Controls
Users can customize simulation speed (Very Fast to Very Slow), set the number of drivers (2-10), choose starting districts, select vehicle types, and pick driver strategies. The simulation provides real-time feedback and detailed statistics throughout operation.

## Technical Implementation

### Graph Structure
The transportation network uses NetworkX undirected graphs with weighted edges representing distances. Districts are created as node clusters with dense intra-cluster connections and sparse inter-cluster connections, mimicking real urban geography.

### Pathfinding Algorithm
Dijkstra's algorithm finds optimal paths between nodes using distance weights. The system handles path failures gracefully and provides alternative routing when direct paths are unavailable.

### Visualization System
Real-time matplotlib visualization shows:
- Driver positions (black circles, larger when moving)
- Waiting customers (green circles)
- Destinations (orange circles)
- Hotspot nodes (red circles, larger than regular nodes)
- Regular network nodes (light blue circles)

### Customer Assignment Logic
Instead of simple closest-driver assignment, the system uses strategy-based evaluation where each driver scores available customers according to their optimization criteria. This creates more realistic driver behavior and competition dynamics.

### Simulation Timing
The system operates on simulated time that advances faster than real-time. Each simulation step represents 10 minutes of simulated time, allowing observation of daily demand patterns within reasonable execution periods.

## Economic Analysis Capabilities

### Profit Tracking
Each driver maintains comprehensive financial records including:
- Total distance traveled
- Total earnings from completed trips
- Total fuel and operating costs
- Net profit calculations
- Per-trip and per-mile profitability metrics

### Vehicle Comparison
The three vehicle types allow analysis of:
- Fuel efficiency impact on profitability
- Operating cost differences
- Break-even analysis for vehicle investments
- Long-term profitability projections

### Strategy Effectiveness
Different driver strategies can be compared across:
- Total trips completed
- Average profit per trip
- Efficiency metrics (profit per mile/time)
- Customer satisfaction (pickup times)

## Simulation Scenarios

### Peak Hour Analysis
Run simulations during different time periods to observe:
- Rush hour demand spikes
- Driver distribution effects
- Hotspot migration impacts
- Pricing optimization opportunities

### Fleet Composition Studies
Experiment with different combinations of:
- Vehicle type distributions
- Strategy mix among drivers
- Driver count optimization
- Geographic coverage analysis

### Market Dynamics
Observe emergent behaviors such as:
- Driver clustering around hotspots
- Competition for high-value customers
- Geographic service gaps
- Demand-supply imbalances

## Usage Instructions

### Basic Operation
1. Run the main.py file to start the simulation
2. Choose "Setup Drivers" to configure your fleet
3. Select your custom driver's starting district, vehicle type, and strategy
4. Set the number of additional standard drivers
5. Adjust simulation pace if desired
6. Start the simulation to observe real-time operations

### Advanced Configuration
- Modify hotspot duration in customer.py (duration_minutes parameter)
- Adjust demand patterns in the HOURLY_DEMAND array
- Change vehicle characteristics in vehicle_models.py
- Customize district layouts in graph_manager.py

### Performance Monitoring
The system provides continuous feedback including:
- Real-time driver statistics
- Customer wait times
- System-wide profitability
- Simulation performance metrics

## Data Collection and Analysis

### Metrics Available
- Individual driver performance data
- System-wide operational statistics
- Time-series demand patterns
- Geographic distribution analysis
- Economic performance indicators

### Export Capabilities
All simulation data can be extracted for further analysis including driver logs, customer records, financial summaries, and operational metrics.

## System Requirements

### Dependencies
- Python 3.7+
- NetworkX for graph operations
- Matplotlib for visualization
- NumPy for numerical computations
- Standard library modules (random, time, datetime, collections)

### Performance Considerations
- Simulation speed scales with number of drivers and network size
- Visualization updates may impact performance on slower systems
- Memory usage grows with simulation duration and active entities

## Future Enhancement Opportunities

### Advanced Features
- Machine learning driver strategy optimization
- Real-time pricing algorithms
- Weather and traffic impact modeling
- Multi-modal transportation integration
- Customer preference modeling

### Scalability Improvements
- Database integration for large-scale simulations
- Distributed computing support
- Real-time data streaming
- API integration for external data sources

This simulation system provides a robust foundation for understanding ride-sharing economics, urban transportation dynamics, and multi-agent system behaviors in realistic operational environments.