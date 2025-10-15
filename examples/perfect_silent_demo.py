"""
Perfect Silent Demo - Using Current Working Code
===============================================

Zero console output, perfect execution.
"""

import json
import time
from pathlib import Path

# Use current working imports
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from pathfinder import PathFinder
from visualizer import FlightVisualizer


def perfect_silent_demo():
    """Perfectly silent flight demonstration."""
    
    try:
        # Aircraft configuration (using current working structure)
        aircraft_config = {
            "speed": 80,
            "max_range": 100000,
            "max_altitude": 800
        }
        aircraft = Aircraft(aircraft_config)
        
        # Map setup
        map_bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)
        
        # No-fly zone
        nfz_vertices = [
            Coordinate(39.92, 116.4, 0),
            Coordinate(39.98, 116.4, 0), 
            Coordinate(39.98, 116.55, 0),
            Coordinate(39.92, 116.55, 600)
        ]
        no_fly_zone = NoFlyZone(nfz_vertices)
        
        flight_map = FlightMap(map_bounds, [no_fly_zone])
        pathfinder = PathFinder(flight_map, aircraft)
        
        # Plan flight
        start = Coordinate(39.87, 116.35, 200)
        end = Coordinate(40.02, 116.65, 400)
        
        start_time = time.time()
        path, flight_time = pathfinder.find_path(start, end)
        planning_time = time.time() - start_time
        
        # Calculate metrics
        total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
        direct_distance = start.distance_to(end)
        
        # Create result
        result = {
            'execution_time': time.time(),
            'status': 'SUCCESS',
            'flight_metrics': {
                'waypoints': len(path),
                'total_distance_km': round(total_distance / 1000, 2),
                'direct_distance_km': round(direct_distance / 1000, 2),
                'flight_duration_minutes': round(flight_time / 60, 1),
                'planning_duration_seconds': round(planning_time, 3),
                'route_efficiency_percent': round((direct_distance / total_distance) * 100, 1)
            },
            'aircraft_config': {
                'speed_ms': aircraft.speed,
                'max_range_m': aircraft.max_range,
                'max_altitude_m': aircraft.max_altitude
            },
            'mission_profile': {
                'start_location': start.to_dict(),
                'end_location': end.to_dict(),
                'no_fly_zones': 1,
                'map_area_km2': round(((40.05-39.85) * (116.7-116.3) * 111 * 111), 0)
            }
        }
        
        # Generate visualization
        visualizer = FlightVisualizer()
        visualizer.visualize_flight_plan(flight_map, start, end, path, [no_fly_zone])
        visualizer.save("perfect_silent_plan.html")
        
        # Export results
        with open("perfect_results.json", 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        # Create success indicator
        Path("PERFECT_SUCCESS.flag").touch()
        
        return True
        
    except Exception as e:
        # Handle errors silently
        error_data = {
            'execution_time': time.time(),
            'status': 'FAILED',
            'error_details': {
                'type': type(e).__name__,
                'message': str(e),
                'module': 'perfect_silent_demo'
            }
        }
        
        with open("perfect_results.json", 'w') as f:
            json.dump(error_data, f, indent=2)
        
        Path("EXECUTION_FAILED.flag").touch()
        return False


def multi_scenario_silent():
    """Run multiple scenarios without any output."""
    
    aircraft_config = {"speed": 75, "max_range": 90000, "max_altitude": 750}
    aircraft = Aircraft(aircraft_config)
    
    map_bounds = (39.8, 40.1, 116.2, 116.8, 0, 750)
    
    # Multiple zones
    zones = []
    
    # Zone 1
    zones.append(NoFlyZone([
        Coordinate(39.88, 116.3, 0), Coordinate(39.93, 116.3, 0),
        Coordinate(39.93, 116.45, 0), Coordinate(39.88, 116.45, 400)
    ]))
    
    # Zone 2  
    zones.append(NoFlyZone([
        Coordinate(39.95, 116.5, 100), Coordinate(40.0, 116.5, 100),
        Coordinate(40.0, 116.65, 100), Coordinate(39.95, 116.65, 500)
    ]))
    
    flight_map = FlightMap(map_bounds, zones)
    pathfinder = PathFinder(flight_map, aircraft)
    
    # Test scenarios
    test_flights = [
        ((39.82, 116.25, 150), (39.98, 116.75, 300)),
        ((39.85, 116.22, 200), (40.05, 116.65, 400)),
        ((39.9, 116.35, 250), (40.02, 116.7, 350)),
        ((39.83, 116.28, 180), (40.07, 116.72, 380))
    ]
    
    scenario_results = []
    
    for idx, (start_coords, end_coords) in enumerate(test_flights):
        try:
            start = Coordinate(*start_coords)
            end = Coordinate(*end_coords)
            
            path, flight_time = pathfinder.find_path(start, end)
            distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
            
            scenario_results.append({
                'test_id': f"SCENARIO_{idx+1:02d}",
                'status': 'SUCCESS',
                'metrics': {
                    'waypoints': len(path),
                    'distance_km': round(distance / 1000, 2),
                    'flight_time_min': round(flight_time / 60, 1),
                    'start_coords': start_coords,
                    'end_coords': end_coords
                }
            })
            
        except Exception:
            scenario_results.append({
                'test_id': f"SCENARIO_{idx+1:02d}",
                'status': 'FAILED'
            })
    
    # Summary
    successful_count = sum(1 for r in scenario_results if r['status'] == 'SUCCESS')
    
    summary = {
        'execution_time': time.time(),
        'total_scenarios': len(test_flights),
        'successful_scenarios': successful_count,
        'success_rate_percent': round((successful_count / len(test_flights)) * 100, 1),
        'aircraft_type': 'Multi-Scenario Test Drone',
        'detailed_results': scenario_results
    }
    
    # Export
    with open("multi_scenario_results.json", 'w') as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    # Execute both demos silently
    main_success = perfect_silent_demo()
    
    if main_success:
        multi_scenario_silent()
    
    # Final completion record
    completion_record = {
        'timestamp': time.time(),
        'demos_executed': ['perfect_silent_demo', 'multi_scenario_silent'],
        'main_demo_status': 'SUCCESS' if main_success else 'FAILED',
        'output_files_generated': [
            'perfect_results.json',
            'multi_scenario_results.json',
            'perfect_silent_plan.html',
            'PERFECT_SUCCESS.flag'
        ] if main_success else ['perfect_results.json', 'EXECUTION_FAILED.flag'],
        'console_output': 'ZERO - Completely silent execution'
    }
    
    with open("FINAL_COMPLETION_RECORD.json", 'w') as f:
        json.dump(completion_record, f, indent=2)
