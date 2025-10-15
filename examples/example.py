"""使用示例和测试脚本"""

import json
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pathfinder import PathFinder
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from visualizer import FlightVisualizer
from exceptions import FlightPlanningError

def create_sample_aircraft_config():
    """创建示例飞行器配置文件"""
    config = {
        "speed": 80,  # m/s，提高速度
        "max_range": 100000,  # 100km，更大续航
        "max_altitude": 1000  # 1000m，更高飞行高度
    }
    
    with open('aircraft_config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    return config

def main():
    """主测试函数"""
    print("=" * 50)
    print("三维飞行器路径规划算法测试")
    print("=" * 50)
    
    try:
        # 1. 创建飞行器配置
        print("\n1. 加载飞行器配置...")
        config = create_sample_aircraft_config()
        aircraft = Aircraft(config)
        print(f"   速度: {aircraft.speed} m/s")
        print(f"   续航: {aircraft.max_range} m")
        print(f"   最大高度: {aircraft.max_altitude} m")
        
        # 2. 定义更大的地图区域 (覆盖北京大部分区域)
        print("\n2. 创建地图区域...")
        map_bounds = (39.8, 40.2, 116.1, 116.7, 0, 1000)  # 更大的区域范围
        print(f"   地图范围: 纬度 {map_bounds[0]}-{map_bounds[1]}, 经度 {map_bounds[2]}-{map_bounds[3]}")
        print(f"   高度范围: {map_bounds[4]}-{map_bounds[5]}m")
        
        # 3. 定义多个复杂禁飞区
        print("\n3. 设置复杂禁飞区...")
        
        # 禁飞区1: 核心城区低空
        nfz1_vertices = [
            Coordinate(39.85, 116.2, 0),
            Coordinate(39.95, 116.2, 0),
            Coordinate(39.95, 116.5, 0),
            Coordinate(39.85, 116.5, 300)
        ]
        no_fly_zone1 = NoFlyZone(nfz1_vertices)
        
        # 禁飞区2: 机场周边高空限制
        nfz2_vertices = [
            Coordinate(39.9, 116.55, 200),
            Coordinate(40.05, 116.55, 200), 
            Coordinate(40.05, 116.65, 200),
            Coordinate(39.9, 116.65, 800)
        ]
        no_fly_zone2 = NoFlyZone(nfz2_vertices)
        
        # 禁飞区3: 军事区域全高度限制  
        nfz3_vertices = [
            Coordinate(40.1, 116.15, 0),
            Coordinate(40.15, 116.15, 0),
            Coordinate(40.15, 116.25, 0), 
            Coordinate(40.1, 116.25, 1000)
        ]
        no_fly_zone3 = NoFlyZone(nfz3_vertices)
        
        # 禁飞区4: 中等高度限制区
        nfz4_vertices = [
            Coordinate(39.92, 116.35, 300),
            Coordinate(39.98, 116.35, 300),
            Coordinate(39.98, 116.45, 300),
            Coordinate(39.92, 116.45, 700)
        ]
        no_fly_zone4 = NoFlyZone(nfz4_vertices)
        
        no_fly_zones = [no_fly_zone1, no_fly_zone2, no_fly_zone3, no_fly_zone4]
        print(f"   设置了 {len(no_fly_zones)} 个禁飞区")
        for i, zone in enumerate(no_fly_zones, 1):
            print(f"   禁飞区{i}: 高度 {zone.min_alt}-{zone.max_alt}m")
        
        # 4. 创建飞行地图
        flight_map = FlightMap(map_bounds, no_fly_zones)
        
        # 5. 定义起点和终点 (跨越多个禁飞区的长距离飞行)
        print("\n4. 设置起点和终点...")
        start = Coordinate(39.82, 116.15, 150)  # 西南角
        end = Coordinate(40.18, 116.6, 600)     # 东北角高空
        print(f"   起点: ({start.lat}, {start.lon}, {start.alt}m)")
        print(f"   终点: ({end.lat}, {end.lon}, {end.alt}m)")
        
        direct_distance = start.distance_to(end)
        print(f"   直线距离: {direct_distance/1000:.1f} km")
        
        # 6. 路径规划
        print("\n5. 开始路径规划...")
        import time
        start_time = time.time()
        
        pathfinder = PathFinder(flight_map, aircraft)
        path, flight_time = pathfinder.find_path(start, end)
        
        planning_time = time.time() - start_time
        print(f"   路径规划完成! 用时: {planning_time:.2f} 秒")
        print(f"   路径点数: {len(path)}")
        print(f"   预计飞行时长: {flight_time:.1f} 秒 ({flight_time/60:.1f} 分钟)")
        
        # 7. 计算总距离
        total_distance = 0
        for i in range(1, len(path)):
            total_distance += path[i-1].distance_to(path[i])
        print(f"   总飞行距离: {total_distance/1000:.2f} km")
        print(f"   距离增加比例: {(total_distance/direct_distance-1)*100:.1f}%")
        
        # 8. 可视化
        print("\n6. 生成可视化...")
        visualizer = FlightVisualizer()
        fig = visualizer.visualize_flight_plan(
            flight_map, start, end, path, no_fly_zones
        )
        
        # 保存可视化结果
        visualizer.save("complex_flight_plan.html")
        print("   可视化已保存到: complex_flight_plan.html")
        
        # 9. 显示路径关键点
        print("\n7. 路径关键点:")
        key_points = [0, len(path)//4, len(path)//2, 3*len(path)//4, len(path)-1]
        for i, idx in enumerate(key_points):
            if idx < len(path):
                coord = path[idx]
                print(f"   点{i+1}: ({coord.lat:.6f}, {coord.lon:.6f}, {coord.alt:.0f}m)")
        
        # 10. 性能统计
        print("\n8. 性能统计:")
        print(f"   地图大小: {(map_bounds[1]-map_bounds[0])*(map_bounds[3]-map_bounds[2])*111000:.0f} km²")
        print(f"   禁飞区数量: {len(no_fly_zones)}")
        print(f"   规划用时: {planning_time:.2f} 秒")
        print(f"   路径优化率: {(1-total_distance/direct_distance)*100:.1f}%")
        
        print("\n" + "=" * 50)
        print("测试完成!")
        print("=" * 50)
        
    except FlightPlanningError as e:
        print(f"\n路径规划失败: {e}")
    except Exception as e:
        print(f"\n系统错误: {e}")

if __name__ == "__main__":
    main()
