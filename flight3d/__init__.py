"""
Flight3D - Advanced 3D Flight Path Planning Library
==================================================

A high-performance Python library for 3D aircraft flight path planning with obstacle avoidance,
real-time visualization, and comprehensive geospatial support.

Key Features:
- Advanced A* pathfinding algorithm optimized for 3D airspace
- Real-time interactive 3D visualization with Plotly
- Complex no-fly zone modeling with polyhedral constraints
- Multi-aircraft coordination and conflict resolution
- High-performance geospatial calculations
- Comprehensive testing and documentation
- Easy integration with existing flight management systems

Basic Usage:
-----------
>>> from flight3d import FlightPlanner, Aircraft, NoFlyZone
>>> 
>>> # Create aircraft configuration
>>> aircraft = Aircraft(speed=80, max_range=100000, max_altitude=1000)
>>> 
>>> # Define map boundaries (lat_min, lat_max, lon_min, lon_max, alt_min, alt_max)
>>> bounds = (39.8, 40.2, 116.2, 116.8, 0, 1000)
>>> 
>>> # Create flight planner
>>> planner = FlightPlanner(bounds=bounds, aircraft=aircraft)
>>> 
>>> # Plan flight path
>>> start = (39.85, 116.25, 200)  # (lat, lon, alt)
>>> end = (40.15, 116.75, 400)
>>> 
>>> path, flight_time = planner.plan_path(start, end)
>>> print(f"Flight planned: {len(path)} waypoints, {flight_time/60:.1f} minutes")
>>> 
>>> # Visualize the result
>>> planner.visualize(path, save_as="flight_plan.html")

Advanced Features:
-----------------
- Custom no-fly zones with complex 3D geometries
- Real-time path optimization and re-planning
- Multi-objective optimization (time, fuel, safety)
- Weather and wind integration
- Batch processing for multiple flights
- Export to various formats (KML, GPX, JSON)

For detailed documentation and examples, visit:
https://github.com/yourusername/flight3d
"""

__version__ = "1.0.0"
__author__ = "Flight3D Development Team"
__email__ = "contact@flight3d.dev"
__license__ = "MIT"
__url__ = "https://github.com/yourusername/flight3d"

# Core imports
from .core.models import Aircraft, Coordinate, NoFlyZone, FlightMap
from .core.pathfinder import PathFinder
from .core.planner import FlightPlanner
from .visualization.visualizer import FlightVisualizer
from .exceptions import *

# Convenience imports for easy usage
__all__ = [
    # Core classes
    "FlightPlanner",
    "Aircraft", 
    "Coordinate",
    "NoFlyZone",
    "FlightMap",
    "PathFinder",
    "FlightVisualizer",
    
    # Exceptions
    "FlightPlanningError",
    "NoPathFoundError", 
    "AircraftCapabilityError",
    "InvalidInputError",
    
    # Version info
    "__version__",
    "__author__",
    "__license__",
]

# Package metadata
__package_info__ = {
    "name": "flight3d",
    "version": __version__,
    "description": "Advanced 3D Flight Path Planning Library",
    "long_description": __doc__,
    "author": __author__,
    "author_email": __email__,
    "url": __url__,
    "license": __license__,
    "keywords": ["flight", "pathfinding", "3d", "aviation", "planning", "astar", "visualization"],
    "classifiers": [
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9", 
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
}
