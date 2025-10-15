"""性能对比测试"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pathfinder import PathFinder
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from visualizer import FlightVisualizer
from exceptions import FlightPlanningError

def create_complex_scenario():
    """创建复杂测试场景"""
    # 大范围地图
    map_bounds = (39.5, 40.5, 115.8, 117.0, 0, 1500)
    
    # 多个复杂禁飞区
    no_fly_zones = []
    
    # 创建网格状禁飞区模拟复杂城市环境
    for i in range(5):
        for j in range(3):
            lat_start = 39.6 + i * 0.15
            lon_start = 116.0 + j * 0.3
            
            vertices = [
                Coordinate(lat_start, lon_start, 0),
                Coordinate(lat_start + 0.08, lon_start, 0),
                Coordinate(lat_start + 0.08, lon_start + 0.15, 0),
                Coordinate(lat_start, lon_start + 0.15, 400 + i * 100)
            ]
            no_fly_zones.append(NoFlyZone(vertices))
    
    return map_bounds, no_fly_zones

def performance_test():
    """性能测试"""
    print("=" * 60)
    print("三维飞行器路径规划 - 性能测试")
    print("=" * 60)
    
    # 飞行器配置
    aircraft_config = {
        "speed": 100,
        "max_range": 150000,
        "max_altitude": 1500
    }
    aircraft = Aircraft(aircraft_config)
    
    # 创建复杂场景
    map_bounds, no_fly_zones = create_complex_scenario()
    flight_map = FlightMap(map_bounds, no_fly_zones)
    
    print(f"\n测试场景:")
    print(f"  地图范围: {map_bounds}")
    print(f"  禁飞区数量: {len(no_fly_zones)}")
    print(f"  地图面积: {(map_bounds[1]-map_bounds[0])*(map_bounds[3]-map_bounds[2])*111000:.0f} km²")
    
    # 测试用例
    test_cases = [
        {
            "name": "短距离飞行",
            "start": Coordinate(39.55, 115.9, 200),
            "end": Coordinate(39.75, 116.2, 300)
        },
        {
            "name": "中距离飞行", 
            "start": Coordinate(39.6, 115.85, 150),
            "end": Coordinate(40.2, 116.5, 800)
        },
        {
            "name": "长距离飞行",
            "start": Coordinate(39.52, 115.82, 100),
            "end": Coordinate(40.48, 116.98, 1200)
        }
    ]
    
    pathfinder = PathFinder(flight_map, aircraft)
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'-'*50}")
        print(f"测试 {i}: {test_case['name']}")
        print(f"{'-'*50}")
        
        start = test_case['start']
        end = test_case['end']
        direct_distance = start.distance_to(end)
        
        print(f"起点: ({start.lat:.3f}, {start.lon:.3f}, {start.alt}m)")
        print(f"终点: ({end.lat:.3f}, {end.lon:.3f}, {end.alt}m)")
        print(f"直线距离: {direct_distance/1000:.2f} km")
        
        try:
            # 路径规划
            start_time = time.time()
            path, flight_time = pathfinder.find_path(start, end)
            planning_time = time.time() - start_time
            
            # 计算总距离
            total_distance = sum(path[i-1].distance_to(path[i]) for i in range(1, len(path)))
            
            # 记录结果
            result = {
                "test_name": test_case['name'],
                "direct_distance": direct_distance,
                "total_distance": total_distance,
                "path_points": len(path),
                "planning_time": planning_time,
                "flight_time": flight_time,
                "detour_ratio": (total_distance / direct_distance - 1) * 100
            }
            results.append(result)
            
            print(f"✓ 规划成功!")
            print(f"  规划时间: {planning_time:.3f} 秒")
            print(f"  路径点数: {len(path)}")
            print(f"  飞行距离: {total_distance/1000:.2f} km")
            print(f"  绕行比例: {result['detour_ratio']:.1f}%")
            print(f"  飞行时长: {flight_time/60:.1f} 分钟")
            
        except FlightPlanningError as e:
            print(f"✗ 规划失败: {e}")
            results.append({
                "test_name": test_case['name'],
                "error": str(e)
            })
    
    # 生成性能报告
    print(f"\n{'='*60}")
    print("性能测试报告")
    print(f"{'='*60}")
    
    successful_tests = [r for r in results if 'error' not in r]
    if successful_tests:
        avg_planning_time = sum(r['planning_time'] for r in successful_tests) / len(successful_tests)
        avg_detour = sum(r['detour_ratio'] for r in successful_tests) / len(successful_tests)
        total_points = sum(r['path_points'] for r in successful_tests)
        
        print(f"成功测试: {len(successful_tests)}/{len(test_cases)}")
        print(f"平均规划时间: {avg_planning_time:.3f} 秒")
        print(f"平均绕行比例: {avg_detour:.1f}%")
        print(f"总路径点数: {total_points}")
        print(f"算法效率: {total_points/sum(r['planning_time'] for r in successful_tests):.0f} 点/秒")
    
    # 可视化最复杂的测试用例
    if successful_tests:
        complex_test = max(successful_tests, key=lambda x: x['total_distance'])
        test_case = next(tc for tc in test_cases if tc['name'] == complex_test['test_name'])
        
        print(f"\n生成最复杂场景的可视化: {complex_test['test_name']}")
        path, _ = pathfinder.find_path(test_case['start'], test_case['end'])
        
        visualizer = FlightVisualizer()
        fig = visualizer.visualize_flight_plan(
            flight_map, test_case['start'], test_case['end'], path, no_fly_zones
        )
        
        filename = f"performance_test_{complex_test['test_name'].replace(' ', '_').lower()}.html"
        visualizer.save(filename)
        print(f"可视化已保存到: {filename}")
    
    print(f"\n{'='*60}")
    print("测试完成!")
    print(f"{'='*60}")

if __name__ == "__main__":
    performance_test()
