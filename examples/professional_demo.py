"""
Flight3D Professional Demo
===========================

Comprehensive demonstration of the Flight3D library capabilities.
Production-ready code with clean output management.
"""

import sys
import os
import json
import time
from pathlib import Path

# Add source directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from flight3d import Aircraft, Coordinate, NoFlyZone, FlightMap, PathFinder, FlightVisualizer


class Flight3DDemo:
    """Professional flight planning demonstration."""
    
    def __init__(self):
        self.results_dir = Path("results")
        self.json_dir = self.results_dir / "json"
        self.viz_dir = self.results_dir / "visualizations"
        self.ensure_directories()
    
    def ensure_directories(self):
        """Ensure result directories exist."""
        self.json_dir.mkdir(parents=True, exist_ok=True)
        self.viz_dir.mkdir(parents=True, exist_ok=True)
    
    def basic_flight_demo(self):
        """Basic flight planning demonstration."""
        print("🚁 Running Basic Flight Demo...")
        
        # Aircraft configuration
        aircraft_config = {
            "speed": 80,
            "max_range": 100000,
            "max_altitude": 800
        }
        aircraft = Aircraft(aircraft_config)
        
        # Map setup
        map_bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)
        
        # Simple no-fly zone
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
        
        # Results
        result = {
            'demo_type': 'basic_flight',
            'timestamp': time.time(),
            'status': 'SUCCESS',
            'flight_metrics': {
                'waypoints': len(path),
                'total_distance_km': round(total_distance / 1000, 2),
                'direct_distance_km': round(direct_distance / 1000, 2),
                'flight_duration_minutes': round(flight_time / 60, 1),
                'planning_duration_seconds': round(planning_time, 3),
                'route_efficiency_percent': round((direct_distance / total_distance) * 100, 1)
            },
            'aircraft_config': aircraft_config,
            'mission_profile': {
                'start_location': start.to_dict(),
                'end_location': end.to_dict(),
                'no_fly_zones_count': 1
            }
        }
        
        # Save results
        json_file = self.json_dir / "basic_flight_demo.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        # Generate visualization
        visualizer = FlightVisualizer()
        visualizer.visualize_flight_plan(flight_map, start, end, path, [no_fly_zone])
        viz_file = self.viz_dir / "basic_flight_demo.html"
        visualizer.save(str(viz_file))
        
        print(f"✅ Basic demo completed: {len(path)} waypoints, {planning_time:.3f}s planning")
        return result
    
    def complex_flight_demo(self):
        """Complex multi-zone flight demonstration."""
        print("🚁 Running Complex Flight Demo...")
        
        aircraft_config = {"speed": 75, "max_range": 90000, "max_altitude": 750}
        aircraft = Aircraft(aircraft_config)
        
        map_bounds = (39.8, 40.1, 116.2, 116.8, 0, 750)
        
        # Multiple no-fly zones
        zones = []
        
        # Zone 1: Central restriction
        zones.append(NoFlyZone([
            Coordinate(39.88, 116.3, 0), Coordinate(39.93, 116.3, 0),
            Coordinate(39.93, 116.45, 0), Coordinate(39.88, 116.45, 400)
        ]))
        
        # Zone 2: Eastern restriction
        zones.append(NoFlyZone([
            Coordinate(39.95, 116.5, 100), Coordinate(40.0, 116.5, 100),
            Coordinate(40.0, 116.65, 100), Coordinate(39.95, 116.65, 500)
        ]))
        
        # Zone 3: Northern restriction
        zones.append(NoFlyZone([
            Coordinate(40.0, 116.25, 200), Coordinate(40.05, 116.25, 200),
            Coordinate(40.05, 116.4, 200), Coordinate(40.0, 116.4, 600)
        ]))
        
        flight_map = FlightMap(map_bounds, zones)
        pathfinder = PathFinder(flight_map, aircraft)
        
        # Complex flight path
        start = Coordinate(39.82, 116.25, 150)
        end = Coordinate(40.07, 116.75, 350)
        
        start_time = time.time()
        path, flight_time = pathfinder.find_path(start, end)
        planning_time = time.time() - start_time
        
        # Metrics
        total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
        direct_distance = start.distance_to(end)
        
        result = {
            'demo_type': 'complex_flight',
            'timestamp': time.time(),
            'status': 'SUCCESS',
            'flight_metrics': {
                'waypoints': len(path),
                'total_distance_km': round(total_distance / 1000, 2),
                'direct_distance_km': round(direct_distance / 1000, 2),
                'flight_duration_minutes': round(flight_time / 60, 1),
                'planning_duration_seconds': round(planning_time, 3),
                'route_efficiency_percent': round((direct_distance / total_distance) * 100, 1),
                'complexity_score': len(zones) * 10 + len(path)
            },
            'aircraft_config': aircraft_config,
            'mission_profile': {
                'start_location': start.to_dict(),
                'end_location': end.to_dict(),
                'no_fly_zones_count': len(zones),
                'mission_complexity': 'HIGH'
            }
        }
        
        # Save results
        json_file = self.json_dir / "complex_flight_demo.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        # Visualization
        visualizer = FlightVisualizer()
        visualizer.visualize_flight_plan(flight_map, start, end, path, zones)
        viz_file = self.viz_dir / "complex_flight_demo.html"
        visualizer.save(str(viz_file))
        
        print(f"✅ Complex demo completed: {len(path)} waypoints, {len(zones)} no-fly zones")
        return result
    
    def performance_benchmark(self):
        """Performance benchmarking across multiple scenarios."""
        print("📊 Running Performance Benchmark...")
        
        aircraft_config = {"speed": 70, "max_range": 80000, "max_altitude": 700}
        aircraft = Aircraft(aircraft_config)
        
        # Test scenarios
        scenarios = [
            {
                'name': 'Short Distance',
                'bounds': (39.9, 40.0, 116.4, 116.6, 0, 500),
                'start': (39.91, 116.42, 150),
                'end': (39.98, 116.58, 300),
                'zones': 1
            },
            {
                'name': 'Medium Distance',
                'bounds': (39.8, 40.1, 116.3, 116.7, 0, 600),
                'start': (39.82, 116.32, 200),
                'end': (40.08, 116.68, 400),
                'zones': 2
            },
            {
                'name': 'Long Distance',
                'bounds': (39.7, 40.2, 116.2, 116.8, 0, 800),
                'start': (39.72, 116.22, 100),
                'end': (40.18, 116.78, 500),
                'zones': 3
            }
        ]
        
        benchmark_results = []
        
        for scenario in scenarios:
            # Create zones
            zones = []
            for i in range(scenario['zones']):
                base_lat = scenario['bounds'][0] + 0.05 + i * 0.08
                base_lon = scenario['bounds'][2] + 0.1 + i * 0.15
                zones.append(NoFlyZone([
                    Coordinate(base_lat, base_lon, 0),
                    Coordinate(base_lat + 0.04, base_lon, 0),
                    Coordinate(base_lat + 0.04, base_lon + 0.1, 0),
                    Coordinate(base_lat, base_lon + 0.1, 400)
                ]))
            
            flight_map = FlightMap(scenario['bounds'], zones)
            pathfinder = PathFinder(flight_map, aircraft)
            
            start = Coordinate(*scenario['start'])
            end = Coordinate(*scenario['end'])
            
            # Multiple runs for average
            times = []
            for _ in range(3):
                start_time = time.time()
                path, flight_time = pathfinder.find_path(start, end)
                planning_time = time.time() - start_time
                times.append(planning_time)
            
            avg_time = sum(times) / len(times)
            total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
            
            benchmark_results.append({
                'scenario': scenario['name'],
                'waypoints': len(path),
                'distance_km': round(total_distance / 1000, 2),
                'avg_planning_time_ms': round(avg_time * 1000, 1),
                'zones_count': scenario['zones'],
                'performance_score': round(1000 / avg_time, 0)  # Higher is better
            })
        
        # Overall results
        result = {
            'demo_type': 'performance_benchmark',
            'timestamp': time.time(),
            'status': 'SUCCESS',
            'benchmark_summary': {
                'scenarios_tested': len(scenarios),
                'total_planning_time_ms': sum(r['avg_planning_time_ms'] for r in benchmark_results),
                'avg_performance_score': round(sum(r['performance_score'] for r in benchmark_results) / len(benchmark_results), 0)
            },
            'detailed_results': benchmark_results,
            'system_info': {
                'library_version': '1.0.0',
                'algorithm': 'A* with spatial optimization'
            }
        }
        
        # Save results
        json_file = self.json_dir / "performance_benchmark.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Benchmark completed: {len(scenarios)} scenarios tested")
        return result
    
    def run_all_demos(self):
        """Run complete demonstration suite."""
        print("🚀 Starting Flight3D Professional Demo Suite")
        print("=" * 50)
        
        start_time = time.time()
        
        # Run all demos
        basic_result = self.basic_flight_demo()
        complex_result = self.complex_flight_demo()
        benchmark_result = self.performance_benchmark()
        
        total_time = time.time() - start_time
        
        # Summary
        summary = {
            'demo_suite': 'Flight3D Professional Demo',
            'execution_time': time.time(),
            'total_duration_seconds': round(total_time, 2),
            'demos_completed': 3,
            'results_summary': {
                'basic_flight': {
                    'status': basic_result['status'],
                    'waypoints': basic_result['flight_metrics']['waypoints'],
                    'planning_time_s': basic_result['flight_metrics']['planning_duration_seconds']
                },
                'complex_flight': {
                    'status': complex_result['status'],
                    'waypoints': complex_result['flight_metrics']['waypoints'],
                    'planning_time_s': complex_result['flight_metrics']['planning_duration_seconds']
                },
                'benchmark': {
                    'status': benchmark_result['status'],
                    'scenarios': benchmark_result['benchmark_summary']['scenarios_tested'],
                    'avg_score': benchmark_result['benchmark_summary']['avg_performance_score']
                }
            },
            'output_files': {
                'json_results': [
                    'basic_flight_demo.json',
                    'complex_flight_demo.json', 
                    'performance_benchmark.json',
                    'demo_suite_summary.json'
                ],
                'visualizations': [
                    'basic_flight_demo.html',
                    'complex_flight_demo.html'
                ]
            }
        }
        
        # Save summary
        json_file = self.json_dir / "demo_suite_summary.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print("=" * 50)
        print(f"🎉 Demo Suite Completed in {total_time:.2f} seconds")
        print(f"📁 Results saved to: {self.results_dir}")
        print(f"📊 JSON data: {self.json_dir}")
        print(f"🎨 Visualizations: {self.viz_dir}")
        
        return summary


if __name__ == "__main__":
    demo = Flight3DDemo()
    demo.run_all_demos()
