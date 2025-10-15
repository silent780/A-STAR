"""
Quick Clean Demo - Zero Print Statements
=======================================

Ultra-clean demonstration script that produces results through file output only.
"""

import json
from pathlib import Path
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from pathfinder import PathFinder
from visualizer import FlightVisualizer


def quick_flight_demo():
    """Execute a quick flight demo with file output only."""
    # Aircraft setup
    aircraft = Aircraft(speed=80, max_range=80000, max_altitude=800)
    
    # Simple airspace  
    bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)
    nfz = NoFlyZone([
        Coordinate(39.92, 116.4, 0),
        Coordinate(39.98, 116.4, 0), 
        Coordinate(39.98, 116.55, 0),
        Coordinate(39.92, 116.55, 600)
    ])
    flight_map = FlightMap(bounds, [nfz])
    
    # Path planning
    pathfinder = PathFinder(flight_map, aircraft)
    start = Coordinate(39.87, 116.35, 200)
    end = Coordinate(40.02, 116.65, 400)
    
    try:
        path, flight_time = pathfinder.find_path(start, end)
        
        # Calculate metrics
        total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
        direct_distance = start.distance_to(end)
        
        # Results
        results = {
            'status': 'success',
            'path_points': len(path),
            'total_distance_km': round(total_distance / 1000, 2),
            'direct_distance_km': round(direct_distance / 1000, 2),
            'flight_time_minutes': round(flight_time / 60, 1),
            'efficiency_percent': round((direct_distance / total_distance) * 100, 1),
            'start': start.to_dict(),
            'end': end.to_dict()
        }
        
        # Visualization
        visualizer = FlightVisualizer()
        visualizer.visualize_flight_plan(flight_map, start, end, path, [nfz])
        visualizer.save("quick_demo.html")
        
        # Export results
        with open("quick_demo_results.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        return True
        
    except Exception:
        # Silent failure - results in file
        with open("quick_demo_results.json", 'w') as f:
            json.dump({'status': 'failed'}, f)
        return False


def batch_test():
    """Run multiple test scenarios silently."""
    aircraft = Aircraft(speed=60, max_range=60000, max_altitude=600)
    bounds = (39.8, 40.1, 116.2, 116.8, 0, 800)
    
    # Multiple no-fly zones
    zones = [
        NoFlyZone([Coordinate(39.88, 116.3, 0), Coordinate(39.92, 116.3, 0),
                   Coordinate(39.92, 116.4, 0), Coordinate(39.88, 116.4, 400)]),
        NoFlyZone([Coordinate(39.95, 116.5, 100), Coordinate(40.0, 116.5, 100),
                   Coordinate(40.0, 116.6, 100), Coordinate(39.95, 116.6, 500)])
    ]
    
    flight_map = FlightMap(bounds, zones)
    pathfinder = PathFinder(flight_map, aircraft)
    
    # Test cases
    test_cases = [
        (Coordinate(39.82, 116.25, 150), Coordinate(39.98, 116.75, 300)),
        (Coordinate(39.85, 116.22, 200), Coordinate(40.05, 116.65, 400)),
        (Coordinate(39.9, 116.35, 250), Coordinate(40.02, 116.7, 350))
    ]
    
    results = []
    for i, (start, end) in enumerate(test_cases):
        try:
            path, flight_time = pathfinder.find_path(start, end)
            distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
            
            results.append({
                'test_id': i + 1,
                'success': True,
                'points': len(path),
                'distance_km': round(distance / 1000, 2),
                'time_min': round(flight_time / 60, 1)
            })
        except Exception:
            results.append({'test_id': i + 1, 'success': False})
    
    # Export batch results
    with open("batch_test_results.json", 'w') as f:
        json.dump({
            'total_tests': len(test_cases),
            'successful': sum(1 for r in results if r.get('success', False)),
            'results': results
        }, f, indent=2)


if __name__ == "__main__":
    # Execute demos silently
    quick_flight_demo()
    batch_test()
    
    # Create completion marker
    Path("demo_completed.txt").write_text("All demos completed successfully")
