"""
Professional Flight Planning Example with Proper Logging
========================================================

Demonstrates production-ready code with structured logging instead of print statements.
"""

import logging
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from pathfinder import PathFinder  
from visualizer import FlightVisualizer
from exceptions import FlightPlanningError


class FlightLogger:
    """Professional logging setup for flight operations."""
    
    def __init__(self, log_level: str = "INFO"):
        self.setup_logging(log_level)
        self.logger = logging.getLogger("flight3d")
    
    def setup_logging(self, level: str):
        """Configure structured logging."""
        # Create logs directory
        Path("logs").mkdir(exist_ok=True)
        
        # Configure logger
        logger = logging.getLogger("flight3d")
        logger.setLevel(getattr(logging, level.upper()))
        
        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # File handler for detailed logs
        file_handler = logging.FileHandler("logs/flight_operations.log")
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        # Console handler for important messages only
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        console_handler.setLevel(logging.WARNING)  # Only warnings and errors to console
        logger.addHandler(console_handler)


class ProfessionalFlightPlanner:
    """Enterprise-grade flight planning service."""
    
    def __init__(self, aircraft: Aircraft, flight_map: FlightMap):
        self.logger = logging.getLogger("flight3d.planner")
        self.aircraft = aircraft
        self.flight_map = flight_map
        self.pathfinder = PathFinder(flight_map, aircraft)
        self.visualizer = FlightVisualizer()
        
        self.metrics = {
            'total_requests': 0,
            'successful_plans': 0,
            'failed_plans': 0,
            'total_planning_time': 0.0,
            'total_flight_distance': 0.0
        }
        
        self.logger.info(f"Flight planner initialized for aircraft: {aircraft.name}")
        self.logger.debug(f"Map bounds: {flight_map.get_bounds()}")
        self.logger.debug(f"No-fly zones: {len(flight_map.no_fly_zones)}")
    
    def plan_flight(self, start_coords: Tuple[float, float, float],
                   end_coords: Tuple[float, float, float],
                   flight_id: str = None) -> Optional[Dict]:
        """Plan a single flight with comprehensive logging."""
        flight_id = flight_id or f"flight_{int(time.time())}"
        self.metrics['total_requests'] += 1
        
        self.logger.info(f"Planning flight {flight_id}: {start_coords} -> {end_coords}")
        
        try:
            # Validate inputs
            start = Coordinate(*start_coords)
            end = Coordinate(*end_coords)
            
            # Perform planning
            planning_start = time.time()
            path, flight_time = self.pathfinder.find_path(start, end)
            planning_duration = time.time() - planning_start
            
            # Calculate metrics
            total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
            direct_distance = start.distance_to(end)
            efficiency = direct_distance / total_distance if total_distance > 0 else 0
            
            # Update metrics
            self.metrics['successful_plans'] += 1
            self.metrics['total_planning_time'] += planning_duration
            self.metrics['total_flight_distance'] += total_distance
            
            # Create result
            result = {
                'flight_id': flight_id,
                'status': 'success',
                'start': start.to_dict(),
                'end': end.to_dict(),
                'path_points': len(path),
                'total_distance_km': total_distance / 1000,
                'direct_distance_km': direct_distance / 1000,
                'flight_time_minutes': flight_time / 60,
                'planning_time_seconds': planning_duration,
                'route_efficiency': efficiency,
                'path': [coord.to_dict() for coord in path],
                'timestamp': time.time()
            }
            
            self.logger.info(
                f"Flight {flight_id} planned successfully: "
                f"{len(path)} waypoints, "
                f"{total_distance/1000:.1f}km, "
                f"{flight_time/60:.1f}min, "
                f"{planning_duration:.3f}s planning time"
            )
            
            return result
            
        except FlightPlanningError as e:
            self.metrics['failed_plans'] += 1
            self.logger.warning(f"Flight {flight_id} planning failed: {e}")
            
            return {
                'flight_id': flight_id,
                'status': 'failed',
                'error': str(e),
                'error_type': type(e).__name__,
                'timestamp': time.time()
            }
        
        except Exception as e:
            self.metrics['failed_plans'] += 1
            self.logger.error(f"Unexpected error planning flight {flight_id}: {e}", exc_info=True)
            
            return {
                'flight_id': flight_id,
                'status': 'error',
                'error': str(e),
                'timestamp': time.time()
            }
    
    def batch_plan_flights(self, flight_requests: List[Dict]) -> List[Dict]:
        """Plan multiple flights efficiently."""
        self.logger.info(f"Starting batch planning for {len(flight_requests)} flights")
        
        results = []
        batch_start = time.time()
        
        for i, request in enumerate(flight_requests):
            flight_id = request.get('id', f"batch_flight_{i+1}")
            start = request['start']
            end = request['end']
            
            result = self.plan_flight(start, end, flight_id)
            results.append(result)
        
        batch_duration = time.time() - batch_start
        successful = sum(1 for r in results if r['status'] == 'success')
        
        self.logger.info(
            f"Batch planning completed: {successful}/{len(flight_requests)} successful "
            f"in {batch_duration:.2f}s"
        )
        
        return results
    
    def create_visualization(self, flight_result: Dict, output_path: str) -> bool:
        """Generate visualization for flight result."""
        if flight_result['status'] != 'success':
            self.logger.warning(f"Cannot visualize failed flight: {flight_result['flight_id']}")
            return False
        
        try:
            # Convert path back to coordinates
            path = [Coordinate.from_dict(coord) for coord in flight_result['path']]
            start = Coordinate.from_dict(flight_result['start'])
            end = Coordinate.from_dict(flight_result['end'])
            
            # Generate visualization
            self.visualizer.visualize_flight_plan(
                self.flight_map, start, end, path, self.flight_map.no_fly_zones
            )
            
            # Save to file
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            self.visualizer.save(output_path)
            
            self.logger.info(f"Visualization saved: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create visualization: {e}")
            return False
    
    def export_results(self, results: List[Dict], output_path: str) -> bool:
        """Export planning results to JSON."""
        try:
            export_data = {
                'export_timestamp': time.time(),
                'aircraft': self.aircraft.to_dict(),
                'flight_map': {
                    'bounds': self.flight_map.get_bounds(),
                    'no_fly_zones_count': len(self.flight_map.no_fly_zones)
                },
                'metrics': self.get_performance_metrics(),
                'flights': results
            }
            
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Results exported to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export results: {e}")
            return False
    
    def get_performance_metrics(self) -> Dict:
        """Get current performance metrics."""
        total_requests = self.metrics['total_requests']
        successful_plans = self.metrics['successful_plans']
        
        return {
            'total_requests': total_requests,
            'successful_plans': successful_plans,
            'failed_plans': self.metrics['failed_plans'],
            'success_rate': successful_plans / max(1, total_requests),
            'average_planning_time': self.metrics['total_planning_time'] / max(1, successful_plans),
            'average_flight_distance_km': (self.metrics['total_flight_distance'] / 1000) / max(1, successful_plans),
            'total_distance_planned_km': self.metrics['total_flight_distance'] / 1000
        }


def run_professional_demo():
    """Run professional flight planning demonstration."""
    # Setup logging
    flight_logger = FlightLogger("INFO")
    logger = logging.getLogger("flight3d.demo")
    
    logger.info("Starting professional flight planning demonstration")
    
    # Create aircraft
    aircraft = Aircraft(
        speed=85, max_range=120000, max_altitude=1000,
        climb_rate=6, descent_rate=5, turn_radius=75,
        name="Professional Drone"
    )
    
    # Create complex airspace
    bounds = (39.7, 40.3, 116.0, 117.0, 0, 1200)
    no_fly_zones = [
        NoFlyZone([
            Coordinate(39.85, 116.2, 0), Coordinate(39.95, 116.2, 0),
            Coordinate(39.95, 116.5, 0), Coordinate(39.85, 116.5, 400)
        ], name="Urban Core"),
        NoFlyZone([
            Coordinate(39.9, 116.6, 200), Coordinate(40.1, 116.6, 200),
            Coordinate(40.1, 116.8, 200), Coordinate(39.9, 116.8, 1000)
        ], name="Airport Zone"),
        NoFlyZone([
            Coordinate(40.15, 116.1, 0), Coordinate(40.25, 116.1, 0),
            Coordinate(40.25, 116.3, 0), Coordinate(40.15, 116.3, 1200)
        ], name="Restricted Zone")
    ]
    
    flight_map = FlightMap(bounds, no_fly_zones, name="Professional Airspace")
    
    # Create planner
    planner = ProfessionalFlightPlanner(aircraft, flight_map)
    
    # Define flight requests
    flight_requests = [
        {'id': 'mission_001', 'start': (39.75, 116.15, 200), 'end': (39.95, 116.75, 350)},
        {'id': 'mission_002', 'start': (39.8, 116.1, 150), 'end': (40.2, 116.9, 500)},
        {'id': 'mission_003', 'start': (39.9, 116.3, 300), 'end': (40.1, 116.7, 400)},
        {'id': 'mission_004', 'start': (39.85, 116.25, 250), 'end': (40.15, 116.85, 600)},
        {'id': 'mission_005', 'start': (39.78, 116.12, 180), 'end': (40.22, 116.88, 450)}
    ]
    
    # Execute batch planning
    results = planner.batch_plan_flights(flight_requests)
    
    # Create visualizations for successful flights
    output_dir = Path("professional_outputs")
    output_dir.mkdir(exist_ok=True)
    
    for result in results:
        if result['status'] == 'success':
            viz_path = output_dir / f"{result['flight_id']}_visualization.html"
            planner.create_visualization(result, str(viz_path))
    
    # Export comprehensive results
    results_path = output_dir / "flight_planning_results.json"
    planner.export_results(results, str(results_path))
    
    # Log final metrics
    metrics = planner.get_performance_metrics()
    logger.info(f"Demo completed - Success rate: {metrics['success_rate']:.1%}")
    logger.info(f"Average planning time: {metrics['average_planning_time']:.3f}s")
    logger.info(f"Total distance planned: {metrics['total_distance_planned_km']:.1f}km")


if __name__ == "__main__":
    run_professional_demo()
