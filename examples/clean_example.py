"""
Flight3D Clean Usage Example
============================

Professional flight path planning example without any print statements.
Demonstrates clean, production-ready code style.
"""

import json
import time
from typing import List, Tuple, Optional
from pathlib import Path
import sys
import os

# Add parent directory to path to import from src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from flight3d import Aircraft, NoFlyZone, FlightMap, Coordinate, PathFinder, FlightVisualizer
from flight3d.exceptions import FlightPlanningError


class FlightPlanningSession:
    """Professional flight planning session manager."""
    
    def __init__(self, aircraft: Aircraft, flight_map: FlightMap):
        self.aircraft = aircraft
        self.flight_map = flight_map
        self.pathfinder = PathFinder(flight_map, aircraft)
        self.visualizer = FlightVisualizer()
        self.session_data = {
            'flights_planned': 0,
            'total_distance': 0.0,
            'total_time': 0.0,
            'success_rate': 0.0
        }
    
    def plan_flight(self, start: Tuple[float, float, float], 
                   end: Tuple[float, float, float]) -> Optional[dict]:
        """
        Plan a single flight from start to end coordinates.
        
        Returns flight data or None if planning fails.
        """
        try:
            start_coord = Coordinate(*start)
            end_coord = Coordinate(*end)
            
            start_time = time.time()
            path, flight_time = self.pathfinder.find_path(start_coord, end_coord)
            planning_time = time.time() - start_time
            
            # Calculate metrics
            total_distance = sum(
                path[i-1].distance_to(path[i]) 
                for i in range(1, len(path))
            )
            
            direct_distance = start_coord.distance_to(end_coord)
            efficiency = direct_distance / total_distance if total_distance > 0 else 0
            
            flight_data = {
                'start': start_coord.to_dict(),
                'end': end_coord.to_dict(),
                'path_points': len(path),
                'total_distance_km': total_distance / 1000,
                'direct_distance_km': direct_distance / 1000,
                'flight_time_minutes': flight_time / 60,
                'planning_time_seconds': planning_time,
                'efficiency_ratio': efficiency,
                'path_coordinates': [coord.to_dict() for coord in path]
            }
            
            # Update session statistics
            self.session_data['flights_planned'] += 1
            self.session_data['total_distance'] += total_distance
            self.session_data['total_time'] += flight_time
            self._update_success_rate(True)
            
            return flight_data
            
        except FlightPlanningError:
            self._update_success_rate(False)
            return None
    
    def plan_multiple_flights(self, flight_requests: List[Tuple[Tuple[float, float, float], 
                                                             Tuple[float, float, float]]]) -> List[dict]:
        """Plan multiple flights efficiently."""
        results = []
        
        for start, end in flight_requests:
            flight_data = self.plan_flight(start, end)
            if flight_data:
                results.append(flight_data)
        
        return results
    
    def create_visualization(self, flight_data: dict, output_path: str = "flight_plan.html") -> bool:
        """Create interactive 3D visualization."""
        try:
            path_coords = [Coordinate.from_dict(coord) for coord in flight_data['path_coordinates']]
            start_coord = Coordinate.from_dict(flight_data['start'])
            end_coord = Coordinate.from_dict(flight_data['end'])
            
            self.visualizer.visualize_flight_plan(
                self.flight_map, start_coord, end_coord, 
                path_coords, self.flight_map.no_fly_zones
            )
            
            self.visualizer.save(output_path)
            return True
            
        except Exception:
            return False
    
    def export_flight_data(self, flight_data: dict, output_path: str) -> bool:
        """Export flight data to JSON."""
        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(flight_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def get_session_summary(self) -> dict:
        """Get session performance summary."""
        return {
            **self.session_data,
            'average_distance_km': (self.session_data['total_distance'] / 1000) / max(1, self.session_data['flights_planned']),
            'average_time_minutes': (self.session_data['total_time'] / 60) / max(1, self.session_data['flights_planned'])
        }
    
    def _update_success_rate(self, success: bool):
        """Update success rate statistics."""
        total_attempts = self.session_data['flights_planned'] + (0 if success else 1)
        successful_flights = self.session_data['flights_planned'] if success else self.session_data['flights_planned']
        self.session_data['success_rate'] = successful_flights / max(1, total_attempts)


def create_aircraft_configurations() -> dict:
    """Create various aircraft configurations."""
    return {
        'drone_light': Aircraft({
            "speed": 60, "max_range": 50000, "max_altitude": 500
        }),
        'drone_heavy': Aircraft({
            "speed": 80, "max_range": 100000, "max_altitude": 1000
        }),
        'helicopter': Aircraft({
            "speed": 120, "max_range": 300000, "max_altitude": 3000
        })
    }


def create_complex_airspace() -> FlightMap:
    """Create a complex airspace with multiple no-fly zones."""
    # Beijing area bounds
    map_bounds = (39.7, 40.3, 116.0, 117.0, 0, 1500)
    
    # Define multiple no-fly zones
    no_fly_zones = [
        # Downtown core - low altitude restriction
        NoFlyZone([
            Coordinate(39.85, 116.2, 0),
            Coordinate(39.95, 116.2, 0),
            Coordinate(39.95, 116.5, 0),
            Coordinate(39.85, 116.5, 300)
        ]),
        
        # Airport area - high altitude restriction
        NoFlyZone([
            Coordinate(39.9, 116.55, 200),
            Coordinate(40.1, 116.55, 200),
            Coordinate(40.1, 116.75, 200),
            Coordinate(39.9, 116.75, 1200)
        ]),
        
        # Military area - complete restriction
        NoFlyZone([
            Coordinate(40.15, 116.1, 0),
            Coordinate(40.25, 116.1, 0),
            Coordinate(40.25, 116.3, 0),
            Coordinate(40.15, 116.3, 1500)
        ]),
        
        # Industrial area - medium restriction
        NoFlyZone([
            Coordinate(39.95, 116.6, 100),
            Coordinate(40.05, 116.6, 100),
            Coordinate(40.05, 116.8, 100),
            Coordinate(39.95, 116.8, 800)
        ])
    ]
    
    return FlightMap(map_bounds, no_fly_zones)


def run_comprehensive_demo():
    """Run comprehensive flight planning demonstration."""
    # Setup
    aircraft_configs = create_aircraft_configurations()
    airspace = create_complex_airspace()
    
    # Test scenarios
    flight_scenarios = [
        # Short range urban flight
        ((39.75, 116.15, 200), (39.85, 116.45, 250)),
        
        # Medium range suburban flight  
        ((39.8, 116.1, 150), (40.2, 116.8, 400)),
        
        # Long range cross-city flight
        ((39.72, 116.05, 100), (40.28, 116.95, 600)),
        
        # High altitude transit
        ((39.9, 116.2, 800), (40.1, 116.7, 900)),
        
        # Complex obstacle avoidance
        ((39.88, 116.3, 300), (40.15, 116.6, 500))
    ]
    
    results = {}
    
    # Test each aircraft type
    for aircraft_name, aircraft in aircraft_configs.items():
        session = FlightPlanningSession(aircraft, airspace)
        
        # Plan all flights
        flight_results = session.plan_multiple_flights(flight_scenarios)
        
        # Generate visualizations for successful flights
        for i, flight_data in enumerate(flight_results):
            viz_path = f"results/{aircraft_name}_flight_{i+1}.html"
            session.create_visualization(flight_data, viz_path)
            
            # Export flight data
            data_path = f"results/{aircraft_name}_flight_{i+1}.json"
            session.export_flight_data(flight_data, data_path)
        
        # Store session results
        results[aircraft_name] = {
            'session_summary': session.get_session_summary(),
            'flight_data': flight_results
        }
    
    # Export comprehensive results
    Path("results").mkdir(exist_ok=True)
    with open("results/comprehensive_analysis.json", 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    return results


def run_single_flight_demo():
    """Run a single optimized flight demonstration."""
    # Create high-performance aircraft
    aircraft = Aircraft({
        "speed": 100, 
        "max_range": 150000, 
        "max_altitude": 1200
    })
    
    # Create airspace
    airspace = create_complex_airspace()
    
    # Create session
    session = FlightPlanningSession(aircraft, airspace)
    
    # Plan challenging flight
    start = (39.75, 116.1, 200)
    end = (40.25, 116.9, 800)
    
    flight_data = session.plan_flight(start, end)
    
    if flight_data:
        # Create visualization
        session.create_visualization(flight_data, "single_flight_demo.html")
        
        # Export data
        session.export_flight_data(flight_data, "single_flight_demo.json")
        
        return {
            'success': True,
            'flight_data': flight_data,
            'session_summary': session.get_session_summary()
        }
    
    return {'success': False}


def benchmark_performance():
    """Benchmark pathfinding performance across different scenarios."""
    aircraft = Aircraft({"speed": 80, "max_range": 100000, "max_altitude": 1000})
    airspace = create_complex_airspace()
    session = FlightPlanningSession(aircraft, airspace)
    
    # Distance-based test cases
    test_cases = [
        # Short distance (< 10km)
        [((39.85, 116.2, 200), (39.9, 116.25, 250)) for _ in range(5)],
        
        # Medium distance (10-30km)  
        [((39.8, 116.1, 200), (40.0, 116.4, 400)) for _ in range(5)],
        
        # Long distance (> 30km)
        [((39.75, 116.05, 150), (40.2, 116.8, 600)) for _ in range(5)]
    ]
    
    benchmark_results = {}
    
    for category, cases in zip(['short', 'medium', 'long'], test_cases):
        category_results = []
        
        for start, end in cases:
            start_time = time.time()
            flight_data = session.plan_flight(start, end)
            
            if flight_data:
                category_results.append({
                    'planning_time': flight_data['planning_time_seconds'],
                    'path_points': flight_data['path_points'],
                    'efficiency': flight_data['efficiency_ratio']
                })
        
        if category_results:
            benchmark_results[category] = {
                'count': len(category_results),
                'avg_planning_time': sum(r['planning_time'] for r in category_results) / len(category_results),
                'avg_path_points': sum(r['path_points'] for r in category_results) / len(category_results),
                'avg_efficiency': sum(r['efficiency'] for r in category_results) / len(category_results)
            }
    
    # Export benchmark results
    with open("performance_benchmark.json", 'w', encoding='utf-8') as f:
        json.dump(benchmark_results, f, indent=2)
    
    return benchmark_results


if __name__ == "__main__":
    # Run single flight demo
    single_result = run_single_flight_demo()
    
    # Run comprehensive demo
    comprehensive_results = run_comprehensive_demo()
    
    # Run performance benchmark
    benchmark_results = benchmark_performance()
    
    # All results are saved to files - no print statements needed!
