"""可视化测试脚本"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pathfinder import PathFinder
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from visualizer import FlightVisualizer

def test_visualization():
    """测试可视化效果"""
    print("Testing 3D Flight Path Visualization...")
    
    # 创建飞行器
    aircraft_config = {
        "speed": 80,
        "max_range": 100000,
        "max_altitude": 1000
    }
    aircraft = Aircraft(aircraft_config)
    
    # 创建测试地图 - 更大的区域
    map_bounds = (39.8, 40.1, 116.2, 116.7, 0, 1000)
    
    # 创建一个较小的禁飞区
    nfz_vertices = [
        Coordinate(39.92, 116.35, 0),
        Coordinate(39.96, 116.35, 0),
        Coordinate(39.96, 116.45, 0),
        Coordinate(39.92, 116.45, 500)
    ]
    no_fly_zone = NoFlyZone(nfz_vertices)
    
    flight_map = FlightMap(map_bounds, [no_fly_zone])
    
    # 定义起点和终点 - 减少距离
    start = Coordinate(39.85, 116.25, 200)
    end = Coordinate(40.05, 116.6, 300)
    
    print(f"Start: {start.lat:.4f}, {start.lon:.4f}, {start.alt}m")
    print(f"End: {end.lat:.4f}, {end.lon:.4f}, {end.alt}m")
    
    # 路径规划
    pathfinder = PathFinder(flight_map, aircraft)
    path, flight_time = pathfinder.find_path(start, end)
    
    print(f"Path found with {len(path)} points")
    print(f"Flight time: {flight_time/60:.1f} minutes")
    
    # 可视化
    visualizer = FlightVisualizer()
    fig = visualizer.visualize_flight_plan(
        flight_map, start, end, path, [no_fly_zone]
    )
    
    # 保存结果
    filename = "visualization_test.html"
    visualizer.save(filename)
    print(f"Visualization saved to: {filename}")
    
    # 显示路径信息
    print("\nPath waypoints:")
    for i, coord in enumerate(path[::len(path)//5]):
        print(f"  {i}: ({coord.lat:.6f}, {coord.lon:.6f}, {coord.alt:.0f}m)")

if __name__ == "__main__":
    test_visualization()
