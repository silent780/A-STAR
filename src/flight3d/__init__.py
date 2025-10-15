"""
Flight3D: Professional 3D Flight Path Planning Library
======================================================

A high-performance, production-ready Python library for 3D flight path planning 
using the A* algorithm with advanced spatial optimization and interactive visualization.

Author: Flight3D Development Team
License: MIT
Target: 10,000 GitHub stars ⭐
"""

from .core.models import Aircraft, Coordinate, NoFlyZone, FlightMap
from .core.pathfinder import PathFinder
from .visualization.visualizer import FlightVisualizer
from .exceptions import FlightPlanningError, InvalidInputError, PathNotFoundError

__version__ = "1.0.0"
__author__ = "Flight3D Development Team"
__email__ = "contact@flight3d.dev"
__license__ = "MIT"

__all__ = [
    # Core classes
    'Aircraft',
    'Coordinate', 
    'NoFlyZone',
    'FlightMap',
    'PathFinder',
    
    # Visualization
    'FlightVisualizer',
    
    # Exceptions
    'FlightPlanningError',
    'InvalidInputError', 
    'PathNotFoundError',
    
    # Metadata
    '__version__'
]


def quick_plan(aircraft_config, start_coords, end_coords, no_fly_zones=None, map_bounds=None):
    """
    Quick flight planning function for simple use cases.
    
    Args:
        aircraft_config (dict): Aircraft configuration parameters
        start_coords (tuple): Starting coordinates (lat, lon, alt)
        end_coords (tuple): Destination coordinates (lat, lon, alt)
        no_fly_zones (list, optional): List of no-fly zone vertices
        map_bounds (tuple, optional): Map boundaries
    
    Returns:
        tuple: (path, flight_time) where path is list of Coordinates
    """
    aircraft = Aircraft(aircraft_config)
    start = Coordinate(*start_coords)
    end = Coordinate(*end_coords)
    
    # Default map bounds if not provided
    if map_bounds is None:
        lat_margin = abs(end_coords[0] - start_coords[0]) * 0.2 + 0.02
        lon_margin = abs(end_coords[1] - start_coords[1]) * 0.2 + 0.02
        alt_max = max(start_coords[2], end_coords[2]) + 200
        
        map_bounds = (
            min(start_coords[0], end_coords[0]) - lat_margin,
            max(start_coords[0], end_coords[0]) + lat_margin,
            min(start_coords[1], end_coords[1]) - lon_margin,
            max(start_coords[1], end_coords[1]) + lon_margin,
            0,
            alt_max
        )
    
    # Create no-fly zones
    zones = []
    if no_fly_zones:
        for zone_vertices in no_fly_zones:
            coords = [Coordinate(*vertex) for vertex in zone_vertices]
            zones.append(NoFlyZone(coords))
    
    # Plan flight
    flight_map = FlightMap(map_bounds, zones)
    pathfinder = PathFinder(flight_map, aircraft)
    
    return pathfinder.find_path(start, end)


def get_package_info():
    """Get package information."""
    return {
        'name': 'flight3d',
        'version': __version__,
        'description': 'Professional 3D Flight Path Planning Library',
        'author': __author__,
        'license': __license__,
        'features': [
            'A* pathfinding algorithm',
            '3D spatial optimization',
            'Interactive visualization',
            'No-fly zone avoidance',
            'Geographic coordinate support',
            'Performance optimization',
            'Professional API design'
        ],
        'github_target': '10,000 stars ⭐'
    }
