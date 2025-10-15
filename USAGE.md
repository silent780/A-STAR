# Flight3D Usage Guide

## Quick Start

### Run Main Examples
```bash
python example.py           # Complete usage examples with output
python main.py --quick      # Silent quick demo
python main.py --info       # Package information
```

### Run Examples from examples/ folder
```bash
python examples\clean_example.py      # Professional clean demo (silent)
python examples\professional_demo.py  # Full demo suite
```

## Basic Usage

```python
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from flight3d import Aircraft, Coordinate, NoFlyZone, FlightMap, PathFinder, FlightVisualizer

# 1. Create aircraft
aircraft = Aircraft({"speed": 80, "max_range": 100000, "max_altitude": 800})

# 2. Define waypoints
start = Coordinate(39.87, 116.35, 200)
end = Coordinate(40.02, 116.65, 400)

# 3. Create no-fly zone
nfz_vertices = [
    Coordinate(39.92, 116.4, 0),
    Coordinate(39.98, 116.4, 0), 
    Coordinate(39.98, 116.55, 0),
    Coordinate(39.92, 116.55, 600)
]
no_fly_zone = NoFlyZone(nfz_vertices)

# 4. Create flight map
map_bounds = (39.85, 40.05, 116.3, 116.7, 0, 800)
flight_map = FlightMap(map_bounds, [no_fly_zone])

# 5. Plan path
pathfinder = PathFinder(flight_map, aircraft)
path, flight_time = pathfinder.find_path(start, end)

# 6. Visualize
visualizer = FlightVisualizer()
visualizer.visualize_flight_plan(flight_map, start, end, path, [no_fly_zone])
visualizer.save("flight_plan.html")
```

## Output Structure

```
results/
├── json/                    # JSON result files
│   ├── quick_demo.json     # Quick demo results  
│   ├── example_*.json      # Example results
│   └── ...
└── visualizations/         # HTML visualizations
    ├── example_*.html      # Interactive 3D plots
    └── ...
```

## Key Classes

- `Aircraft(config_dict)` - Aircraft configuration
- `Coordinate(lat, lon, alt)` - Geographic coordinate
- `NoFlyZone(vertices_list)` - Obstacle definition
- `FlightMap(bounds, zones)` - Flight environment
- `PathFinder(map, aircraft)` - Path planning algorithm
- `FlightVisualizer()` - 3D visualization

## Features

- Silent execution (no console output by default)
- Professional error handling
- Interactive 3D visualizations
- JSON result export
- Modular architecture
- Production-ready code
