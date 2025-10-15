#!/usr/bin/env python3
"""Flight3D - Professional 3D Flight Path Planning Library"""

import sys
import os
import argparse
import json
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from flight3d import get_package_info, quick_plan
except ImportError as e:
    sys.stderr.write(f"Import Error: {e}\n")
    sys.exit(1)


def show_package_info():
    """Display package information."""
    info = get_package_info()
    sys.stdout.write(f"Flight3D {info['version']}\n")


def quick_demo():
    """Quick demonstration using the convenience function."""
    aircraft_config = {"speed": 75, "max_range": 80000, "max_altitude": 600}
    start_coords = (39.9, 116.4, 200)
    end_coords = (40.0, 116.6, 300)
    
    no_fly_zones = [
        [
            (39.93, 116.45, 0),
            (39.97, 116.45, 0),
            (39.97, 116.55, 0),
            (39.93, 116.55, 400)
        ]
    ]
    
    try:
        path, flight_time = quick_plan(
            aircraft_config=aircraft_config,
            start_coords=start_coords,
            end_coords=end_coords,
            no_fly_zones=no_fly_zones
        )
        
        result = {
            'demo_type': 'quick_demo',
            'waypoints': len(path),
            'flight_time_minutes': round(flight_time/60, 1),
            'start': start_coords,
            'end': end_coords
        }
        
        results_dir = Path("results/json")
        results_dir.mkdir(parents=True, exist_ok=True)
        
        with open(results_dir / "quick_demo.json", 'w') as f:
            json.dump(result, f, indent=2)
        
        return True
        
    except Exception:
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Flight3D Library")
    parser.add_argument('--quick', action='store_true', help='Run quick demo')
    parser.add_argument('--info', action='store_true', help='Show package info')
    parser.add_argument('--version', action='version', version='Flight3D 1.0.0')
    
    args = parser.parse_args()
    
    if args.info:
        show_package_info()
        return
    
    if args.quick:
        success = quick_demo()
        sys.exit(0 if success else 1)
    
    # Default: run quick demo
    success = quick_demo()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
