"""
Ultra Clean Demo - Absolutely Zero Console Output
================================================

Perfect silence. Results communicated through files only.
"""

import json
import time
from pathlib import Path
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from pathfinder import PathFinder
from visualizer import FlightVisualizer


def silent_execution():
    """Execute flight planning with zero console output."""
    
    try:
        # Setup
        aircraft = Aircraft(speed=80, max_range=100000, max_altitude=800)
        bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)
        
        nfz = NoFlyZone([
            Coordinate(39.92, 116.4, 0),
            Coordinate(39.98, 116.4, 0), 
            Coordinate(39.98, 116.55, 0),
            Coordinate(39.92, 116.55, 600)
        ])
        
        flight_map = FlightMap(bounds, [nfz])
        pathfinder = PathFinder(flight_map, aircraft)
        
        # Flight planning
        start = Coordinate(39.87, 116.35, 200)
        end = Coordinate(40.02, 116.65, 400)
        
        start_time = time.time()
        path, flight_time = pathfinder.find_path(start, end)
        planning_time = time.time() - start_time
        
        # Metrics
        total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
        direct_distance = start.distance_to(end)
        
        # Results
        result = {
            'timestamp': time.time(),
            'status': 'success',
            'aircraft': aircraft.name,
            'metrics': {
                'path_points': len(path),
                'total_distance_km': round(total_distance / 1000, 2),
                'direct_distance_km': round(direct_distance / 1000, 2),
                'flight_time_minutes': round(flight_time / 60, 1),
                'planning_time_seconds': round(planning_time, 3),
                'efficiency_percent': round((direct_distance / total_distance) * 100, 1)
            },
            'coordinates': {
                'start': start.to_dict(),
                'end': end.to_dict(),
                'waypoints': len([coord for i, coord in enumerate(path) if i % 5 == 0])
            }
        }
        
        # Generate visualization silently
        visualizer = FlightVisualizer()
        visualizer.visualize_flight_plan(flight_map, start, end, path, [nfz])
        visualizer.save("silent_flight_plan.html")
        
        # Export results
        with open("silent_results.json", 'w') as f:
            json.dump(result, f, indent=2)
        
        # Success marker
        Path("execution_successful.flag").touch()
        
        return True
        
    except Exception as e:
        # Silent error handling
        error_result = {
            'timestamp': time.time(),
            'status': 'error',
            'error_type': type(e).__name__,
            'error_message': str(e)
        }
        
        with open("silent_results.json", 'w') as f:
            json.dump(error_result, f, indent=2)
        
        Path("execution_failed.flag").touch()
        return False


def batch_silent_test():
    """Run multiple scenarios silently."""
    
    aircraft = Aircraft(speed=70, max_range=80000, max_altitude=700)
    bounds = (39.8, 40.1, 116.2, 116.8, 0, 700)
    
    # Create zones
    zones = [
        NoFlyZone([
            Coordinate(39.88, 116.3, 0), Coordinate(39.93, 116.3, 0),
            Coordinate(39.93, 116.45, 0), Coordinate(39.88, 116.45, 400)
        ]),
        NoFlyZone([
            Coordinate(39.95, 116.5, 100), Coordinate(40.0, 116.5, 100),
            Coordinate(40.0, 116.65, 100), Coordinate(39.95, 116.65, 500)
        ])
    ]
    
    flight_map = FlightMap(bounds, zones)
    pathfinder = PathFinder(flight_map, aircraft)
    
    # Test scenarios
    scenarios = [
        ((39.82, 116.25, 150), (39.98, 116.75, 300)),
        ((39.85, 116.22, 200), (40.05, 116.65, 400)),
        ((39.9, 116.35, 250), (40.02, 116.7, 350))
    ]
    
    results = []
    
    for i, (start_coords, end_coords) in enumerate(scenarios):
        try:
            start = Coordinate(*start_coords)
            end = Coordinate(*end_coords)
            
            path, flight_time = pathfinder.find_path(start, end)
            distance = sum(path[j-1].distance_to(path[j]) for j in range(1, len(path)))
            
            results.append({
                'scenario': i + 1,
                'success': True,
                'points': len(path),
                'distance_km': round(distance / 1000, 2),
                'time_min': round(flight_time / 60, 1),
                'start': start.to_dict(),
                'end': end.to_dict()
            })
            
        except Exception:
            results.append({
                'scenario': i + 1,
                'success': False
            })
    
    # Export batch results
    batch_summary = {
        'timestamp': time.time(),
        'total_scenarios': len(scenarios),
        'successful': sum(1 for r in results if r.get('success', False)),
        'failed': sum(1 for r in results if not r.get('success', True)),
        'results': results
    }
    
    with open("batch_silent_results.json", 'w') as f:
        json.dump(batch_summary, f, indent=2)


if __name__ == "__main__":
    # Execute completely silently
    success = silent_execution()
    
    if success:
        batch_silent_test()
    
    # Final completion marker
    completion_data = {
        'completed_at': time.time(),
        'demos_run': ['silent_execution', 'batch_silent_test'],
        'output_files': [
            'silent_results.json',
            'batch_silent_results.json', 
            'silent_flight_plan.html',
            'execution_successful.flag'
        ]
    }
    
    with open("demo_completion.json", 'w') as f:
        json.dump(completion_data, f, indent=2)
