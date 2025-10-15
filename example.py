"""
Flight3D Usage Examples
========================

Complete demonstration of Flight3D library functionality including:
- Basic flight planning
- Complex multi-zone scenarios
- Performance benchmarking
- Visualization generation
- Error handling
"""

import sys
import os
import json
import time
from pathlib import Path

# Add source directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from flight3d import (
    Aircraft, Coordinate, NoFlyZone, FlightMap, PathFinder, FlightVisualizer,
    quick_plan, get_package_info
)


def example_1_basic_flight():
    """Example 1: Basic flight planning"""
    print("Example 1: Basic Flight Planning")
    print("-" * 40)
    
    # Step 1: Create aircraft
    aircraft_config = {
        "speed": 80,           # m/s
        "max_range": 100000,   # meters
        "max_altitude": 800    # meters
    }
    aircraft = Aircraft(aircraft_config)
    print(f"Aircraft created: speed={aircraft.speed}m/s, range={aircraft.max_range}m")
    
    # Step 2: Define coordinates
    start = Coordinate(39.87, 116.35, 200)
    end = Coordinate(40.02, 116.65, 400)
    print(f"Route: {start.to_dict()} -> {end.to_dict()}")
    
    # Step 3: Create map boundaries
    map_bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)  # lat_min, lat_max, lon_min, lon_max, alt_min, alt_max
    
    # Step 4: Create flight map (no obstacles)
    flight_map = FlightMap(map_bounds, [])
    
    # Step 5: Initialize pathfinder
    pathfinder = PathFinder(flight_map, aircraft)
    
    # Step 6: Find path
    start_time = time.time()
    path, flight_time = pathfinder.find_path(start, end)
    planning_time = time.time() - start_time
    
    # Step 7: Calculate metrics
    total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
    direct_distance = start.distance_to(end)
    
    print(f"Path found: {len(path)} waypoints")
    print(f"Total distance: {total_distance/1000:.2f} km")
    print(f"Direct distance: {direct_distance/1000:.2f} km")
    print(f"Flight time: {flight_time/60:.1f} minutes")
    print(f"Planning time: {planning_time:.3f} seconds")
    print(f"Route efficiency: {(direct_distance/total_distance)*100:.1f}%")
    
    # Step 8: Generate visualization
    visualizer = FlightVisualizer()
    visualizer.visualize_flight_plan(flight_map, start, end, path, [])
    viz_file = "results/visualizations/example_1_basic.html"
    Path(viz_file).parent.mkdir(parents=True, exist_ok=True)
    visualizer.save(viz_file)
    print(f"Visualization saved: {viz_file}")
    
    # Step 9: Save results
    result = {
        'example': 'basic_flight',
        'waypoints': len(path),
        'distance_km': round(total_distance/1000, 2),
        'flight_time_min': round(flight_time/60, 1),
        'planning_time_s': round(planning_time, 3),
        'efficiency_percent': round((direct_distance/total_distance)*100, 1)
    }
    
    json_file = "results/json/example_1_basic.json"
    Path(json_file).parent.mkdir(parents=True, exist_ok=True)
    with open(json_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"Results saved: {json_file}")
    print()
    
    return result


def example_2_obstacle_avoidance():
    """Example 2: Flight planning with no-fly zones"""
    print("Example 2: Obstacle Avoidance")
    print("-" * 40)
    
    # Aircraft setup
    aircraft = Aircraft({"speed": 75, "max_range": 90000, "max_altitude": 750})
    
    # Define no-fly zone
    nfz_vertices = [
        Coordinate(39.92, 116.4, 0),    # Bottom-left
        Coordinate(39.98, 116.4, 0),    # Bottom-right
        Coordinate(39.98, 116.55, 0),   # Top-right
        Coordinate(39.92, 116.55, 600)  # Top-left with height
    ]
    no_fly_zone = NoFlyZone(nfz_vertices)
    print(f"No-fly zone created with {len(nfz_vertices)} vertices")
    
    # Map with obstacle
    map_bounds = (39.85, 40.05, 116.3, 116.7, 0, 750)
    flight_map = FlightMap(map_bounds, [no_fly_zone])
    
    # Flight planning
    start = Coordinate(39.87, 116.35, 200)
    end = Coordinate(40.02, 116.65, 400)
    
    pathfinder = PathFinder(flight_map, aircraft)
    path, flight_time = pathfinder.find_path(start, end)
    
    total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
    direct_distance = start.distance_to(end)
    
    print(f"Path with obstacle avoidance: {len(path)} waypoints")
    print(f"Distance: {total_distance/1000:.2f} km (direct: {direct_distance/1000:.2f} km)")
    print(f"Detour factor: {total_distance/direct_distance:.2f}x")
    
    # Visualization with obstacle
    visualizer = FlightVisualizer()
    visualizer.visualize_flight_plan(flight_map, start, end, path, [no_fly_zone])
    viz_file = "results/visualizations/example_2_obstacles.html"
    visualizer.save(viz_file)
    print(f"Visualization with no-fly zone: {viz_file}")
    
    # Save results
    result = {
        'example': 'obstacle_avoidance',
        'waypoints': len(path),
        'distance_km': round(total_distance/1000, 2),
        'direct_distance_km': round(direct_distance/1000, 2),
        'detour_factor': round(total_distance/direct_distance, 2),
        'obstacles': 1
    }
    
    with open("results/json/example_2_obstacles.json", 'w') as f:
        json.dump(result, f, indent=2)
    print()
    
    return result


def example_3_complex_scenario():
    """Example 3: Complex multi-zone scenario"""
    print("Example 3: Complex Multi-Zone Scenario")
    print("-" * 40)
    
    aircraft = Aircraft({"speed": 70, "max_range": 80000, "max_altitude": 700})
    
    # Multiple no-fly zones
    zones = []
    
    # Zone 1: Central restriction
    zones.append(NoFlyZone([
        Coordinate(39.88, 116.3, 0),
        Coordinate(39.93, 116.3, 0),
        Coordinate(39.93, 116.45, 0),
        Coordinate(39.88, 116.45, 400)
    ]))
    
    # Zone 2: Eastern restriction
    zones.append(NoFlyZone([
        Coordinate(39.95, 116.5, 100),
        Coordinate(40.0, 116.5, 100),
        Coordinate(40.0, 116.65, 100),
        Coordinate(39.95, 116.65, 500)
    ]))
    
    # Zone 3: Northern restriction
    zones.append(NoFlyZone([
        Coordinate(40.0, 116.25, 200),
        Coordinate(40.05, 116.25, 200),
        Coordinate(40.05, 116.4, 200),
        Coordinate(40.0, 116.4, 600)
    ]))
    
    print(f"Created {len(zones)} no-fly zones")
    
    # Complex flight
    map_bounds = (39.8, 40.1, 116.2, 116.8, 0, 700)
    flight_map = FlightMap(map_bounds, zones)
    
    start = Coordinate(39.82, 116.25, 150)
    end = Coordinate(40.07, 116.75, 350)
    
    pathfinder = PathFinder(flight_map, aircraft)
    start_time = time.time()
    path, flight_time = pathfinder.find_path(start, end)
    planning_time = time.time() - start_time
    
    total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
    direct_distance = start.distance_to(end)
    
    print(f"Complex path: {len(path)} waypoints")
    print(f"Distance: {total_distance/1000:.2f} km")
    print(f"Planning time: {planning_time:.3f} seconds")
    print(f"Complexity score: {len(zones) * 10 + len(path)}")
    
    # Advanced visualization
    visualizer = FlightVisualizer()
    visualizer.visualize_flight_plan(flight_map, start, end, path, zones)
    viz_file = "results/visualizations/example_3_complex.html"
    visualizer.save(viz_file)
    print(f"Complex scenario visualization: {viz_file}")
    
    result = {
        'example': 'complex_scenario',
        'waypoints': len(path),
        'distance_km': round(total_distance/1000, 2),
        'planning_time_s': round(planning_time, 3),
        'complexity_score': len(zones) * 10 + len(path),
        'zones_count': len(zones)
    }
    
    with open("results/json/example_3_complex.json", 'w') as f:
        json.dump(result, f, indent=2)
    print()
    
    return result


def example_4_quick_planning():
    """Example 4: Using convenience function"""
    print("Example 4: Quick Planning Function")
    print("-" * 40)
    
    # Simple usage with quick_plan function
    aircraft_config = {"speed": 85, "max_range": 95000, "max_altitude": 850}
    start_coords = (39.9, 116.4, 250)
    end_coords = (40.0, 116.6, 350)
    
    # Define no-fly zone as simple coordinates
    no_fly_zones = [
        [
            (39.93, 116.45, 0),
            (39.97, 116.45, 0),
            (39.97, 116.55, 0),
            (39.93, 116.55, 400)
        ]
    ]
    
    print("Using quick_plan convenience function...")
    path, flight_time = quick_plan(
        aircraft_config=aircraft_config,
        start_coords=start_coords,
        end_coords=end_coords,
        no_fly_zones=no_fly_zones
    )
    
    print(f"Quick plan result: {len(path)} waypoints, {flight_time/60:.1f} minutes")
    
    result = {
        'example': 'quick_planning',
        'waypoints': len(path),
        'flight_time_min': round(flight_time/60, 1),
        'start': start_coords,
        'end': end_coords
    }
    
    with open("results/json/example_4_quick.json", 'w') as f:
        json.dump(result, f, indent=2)
    print()
    
    return result


def example_5_performance_test():
    """Example 5: Performance testing"""
    print("Example 5: Performance Testing")
    print("-" * 40)
    
    aircraft = Aircraft({"speed": 75, "max_range": 85000, "max_altitude": 750})
    
    # Test different scenario sizes
    scenarios = [
        {'name': 'Small', 'size': 0.1, 'zones': 1},
        {'name': 'Medium', 'size': 0.2, 'zones': 2},
        {'name': 'Large', 'size': 0.3, 'zones': 3}
    ]
    
    results = []
    
    for scenario in scenarios:
        # Create scenario
        size = scenario['size']
        bounds = (39.9-size, 39.9+size, 116.5-size, 116.5+size, 0, 600)
        
        zones = []
        for i in range(scenario['zones']):
            offset = i * 0.05
            zones.append(NoFlyZone([
                Coordinate(39.9-size/2+offset, 116.5-size/2+offset, 0),
                Coordinate(39.9-size/2+offset+0.04, 116.5-size/2+offset, 0),
                Coordinate(39.9-size/2+offset+0.04, 116.5-size/2+offset+0.08, 0),
                Coordinate(39.9-size/2+offset, 116.5-size/2+offset+0.08, 300)
            ]))
        
        flight_map = FlightMap(bounds, zones)
        pathfinder = PathFinder(flight_map, aircraft)
        
        start = Coordinate(bounds[0]+0.01, bounds[2]+0.01, 200)
        end = Coordinate(bounds[1]-0.01, bounds[3]-0.01, 300)
        
        # Time the planning
        start_time = time.time()
        path, flight_time = pathfinder.find_path(start, end)
        planning_time = time.time() - start_time
        
        result = {
            'scenario': scenario['name'],
            'planning_time_ms': round(planning_time * 1000, 1),
            'waypoints': len(path),
            'zones': scenario['zones']
        }
        results.append(result)
        
        print(f"{scenario['name']} scenario: {planning_time*1000:.1f}ms, {len(path)} waypoints")
    
    # Save performance results
    perf_result = {
        'example': 'performance_test',
        'scenarios': results,
        'avg_time_ms': round(sum(r['planning_time_ms'] for r in results) / len(results), 1)
    }
    
    with open("results/json/example_5_performance.json", 'w') as f:
        json.dump(perf_result, f, indent=2)
    print()
    
    return perf_result


def example_6_error_handling():
    """Example 6: Error handling demonstration"""
    print("Example 6: Error Handling")
    print("-" * 40)
    
    try:
        from flight3d.exceptions import InvalidInputError, NoPathFoundError
    except ImportError:
        print("Exception classes not available, skipping error demo")
        return
    
    # Test invalid aircraft config
    try:
        invalid_aircraft = Aircraft({"speed": -10})  # Invalid speed
    except InvalidInputError as e:
        print(f"Caught invalid aircraft config: {type(e).__name__}")
    except Exception as e:
        print(f"Caught aircraft error: {type(e).__name__}")
    
    print("Error handling demonstration completed")
    print()


def show_package_info():
    """Display package information"""
    print("Package Information")
    print("=" * 40)
    
    info = get_package_info()
    for key, value in info.items():
        if key == 'features':
            print(f"{key}:")
            for feature in value:
                print(f"  - {feature}")
        else:
            print(f"{key}: {value}")
    print()


def main():
    """Run all examples"""
    print("Flight3D Complete Usage Examples")
    print("=" * 50)
    print()
    
    # Package info
    show_package_info()
    
    # Run all examples
    results = []
    
    try:
        results.append(example_1_basic_flight())
        results.append(example_2_obstacle_avoidance())
        results.append(example_3_complex_scenario())
        results.append(example_4_quick_planning())
        results.append(example_5_performance_test())
        example_6_error_handling()
        
        # Summary
        print("Summary")
        print("-" * 40)
        total_examples = len(results)
        total_waypoints = sum(r.get('waypoints', 0) for r in results)
        
        print(f"Examples completed: {total_examples}")
        print(f"Total waypoints generated: {total_waypoints}")
        print("Output files:")
        print("  JSON results: results/json/example_*.json")
        print("  Visualizations: results/visualizations/example_*.html")
        
        # Create summary file
        summary = {
            'examples_run': total_examples,
            'total_waypoints': total_waypoints,
            'results': results,
            'output_locations': {
                'json': 'results/json/',
                'visualizations': 'results/visualizations/'
            }
        }
        
        with open("results/json/examples_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
        print()
        print("All examples completed successfully!")
        
    except Exception as e:
        print(f"Example failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
