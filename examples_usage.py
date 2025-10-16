"""
2D路径规划使用示例
演示如何使用不同网格密度来平衡精度和性能
"""

from path_planner_2d import PathPlanner2D, Point2D, Polygon2D, quick_plan_2d
import time

def example_basic_usage():
    """基本使用示例"""
    print("📍 基本使用示例")
    print("=" * 40)
    
    # 方法1: 使用PathPlanner2D类 (推荐)
    planner = PathPlanner2D(grid_resolution=0.1)
    
    start = Point2D(0, 0)
    end = Point2D(10, 10)
    
    # 定义矩形障碍物
    obstacle = Polygon2D([
        Point2D(4, 4), Point2D(8, 4), 
        Point2D(8, 8), Point2D(4, 8)
    ])
    
    path, distance, fig = planner.plan_and_visualize(
        start, end, [obstacle],
        save_html="results/grid_test/example_basic.html"
    )
    
    print(f"✅ 路径规划完成!")
    print(f"   路径点数: {len(path)}")
    print(f"   总距离: {distance:.2f}")
    print(f"   可视化: results/grid_test/example_basic.html")


def example_grid_density_comparison():
    """网格密度对比示例"""
    print("\n🔬 网格密度对比示例")
    print("=" * 40)
    
    # 同一个场景，不同网格密度
    start_xy = (0, 0)
    end_xy = (10, 10)
    obstacles = [[(3, 3), (7, 3), (7, 7), (3, 7)]]  # 中心障碍物
    
    densities = {
        "粗糙": 0.5,    # 快速，适合实时
        "中等": 0.1,    # 平衡，一般推荐
        "精细": 0.05    # 精确，适合离线
    }
    
    results = []
    
    for name, density in densities.items():
        print(f"\n🔍 测试 {name} 网格 (密度 {density})")
        
        start_time = time.time()
        result = quick_plan_2d(
            start_xy=start_xy,
            end_xy=end_xy,
            grid_density=density,
            obstacles=obstacles,
            save_html=f"results/grid_test/example_{name}_grid.html"
        )
        planning_time = time.time() - start_time
        
        print(f"   路径点数: {result['waypoints']}")
        print(f"   总距离: {result['total_distance']:.3f}")
        print(f"   效率: {result['efficiency_percent']:.1f}%")
        print(f"   计算时间: {planning_time:.3f}秒")
        print(f"   可视化: results/grid_test/example_{name}_grid.html")
        
        results.append((name, density, result, planning_time))
    
    # 输出对比
    print(f"\n📊 网格密度对比结果:")
    print(f"{'类型':<8} {'密度':<8} {'路径点':<8} {'距离':<10} {'效率%':<8} {'时间(s)':<10}")
    print("-" * 60)
    
    for name, density, result, timing in results:
        print(f"{name:<8} {density:<8} {result['waypoints']:<8} "
              f"{result['total_distance']:<10.3f} {result['efficiency_percent']:<8.1f} {timing:<10.3f}")
    
    print(f"\n💡 选择建议:")
    print(f"   - 实时应用 (如无人机导航): 使用粗糙网格 (0.3-0.5)")
    print(f"   - 一般规划应用: 使用中等网格 (0.05-0.1)")
    print(f"   - 高精度离线规划: 使用精细网格 (0.01-0.05)")
    print(f"   📁 所有可视化文件已保存到: results/grid_test/")


def example_complex_scenario():
    """复杂场景示例"""
    print(f"\n🏢 复杂场景示例")
    print("=" * 40)
    
    # 创建复杂的多障碍物场景
    start_xy = (0, 0)
    end_xy = (15, 15)
    
    # 多个不规则障碍物
    obstacles = [
        [(3, 3), (7, 3), (7, 7), (3, 7)],           # 矩形1
        [(9, 1), (13, 2), (12, 6), (8, 5)],         # 不规则四边形
        [(1, 9), (4, 9), (5, 12), (2, 13)],         # 不规则四边形2
        [(10, 9), (14, 10), (13, 14), (9, 13)],     # 不规则四边形3
        [(6, 10), (8, 8), (11, 11), (7, 13)]        # 交叉障碍物
    ]
    
    print(f"场景设置:")
    print(f"   起点: {start_xy}")
    print(f"   终点: {end_xy}")  
    print(f"   障碍物数量: {len(obstacles)}")
    
    # 使用中等精度规划
    result = quick_plan_2d(
        start_xy=start_xy,
        end_xy=end_xy,
        grid_density=0.1,
        obstacles=obstacles,
        save_html="results/grid_test/example_complex.html"
    )
    
    print(f"\n✅ 复杂场景规划完成!")
    print(f"   路径点数: {result['waypoints']}")
    print(f"   总距离: {result['total_distance']:.3f}")
    print(f"   直线距离: {result['direct_distance']:.3f}")
    print(f"   绕行距离: {result['total_distance'] - result['direct_distance']:.3f}")
    print(f"   效率: {result['efficiency_percent']:.1f}%")
    print(f"   可视化: results/grid_test/example_complex.html")


def example_performance_tuning():
    """性能调优示例"""
    print(f"\n⚡ 性能调优示例")
    print("=" * 40)
    
    # 同一场景测试不同密度的性能
    scenario = {
        'start_xy': (0, 0),
        'end_xy': (20, 20),
        'obstacles': [
            [(5, 5), (15, 5), (15, 15), (5, 15)],     # 大中心障碍
            [(2, 2), (4, 2), (4, 18), (2, 18)],       # 左侧长条
            [(16, 2), (18, 2), (18, 18), (16, 18)]    # 右侧长条
        ]
    }
    
    # 测试范围从快到慢
    test_densities = [1.0, 0.5, 0.2, 0.1, 0.05, 0.02]
    
    print("性能测试 (相同场景，不同密度):")
    print(f"{'密度':<8} {'路径点':<8} {'距离':<10} {'效率%':<8} {'时间':<10} {'推荐用途'}")
    print("-" * 65)
    
    for density in test_densities:
        start_time = time.time()
        
        try:
            result = quick_plan_2d(
                **scenario,
                grid_density=density,
                visualize=False  # 关闭可视化提高速度
            )
            
            planning_time = time.time() - start_time
            
            # 根据性能给出推荐
            if planning_time < 0.1:
                use_case = "实时导航"
            elif planning_time < 0.5:
                use_case = "在线规划"
            elif planning_time < 2.0:
                use_case = "离线规划"
            else:
                use_case = "高精度计算"
            
            print(f"{density:<8} {result['waypoints']:<8} {result['total_distance']:<10.3f} "
                  f"{result['efficiency_percent']:<8.1f} {planning_time:<10.3f} {use_case}")
            
        except Exception as e:
            print(f"{density:<8} ERROR - {str(e)}")
    
    print(f"\n💡 调优建议:")
    print(f"   1. 时间要求 < 0.1秒: 选择密度 >= 0.5")
    print(f"   2. 时间要求 < 0.5秒: 选择密度 0.2-0.5")
    print(f"   3. 精度优先: 选择密度 <= 0.1")
    print(f"   4. 极高精度: 选择密度 <= 0.05")


def main():
    """运行所有示例"""
    print("🚁 2D路径规划完整使用示例")
    print("=" * 50)
    
    # 创建结果目录
    import os
    os.makedirs('results/grid_test', exist_ok=True)
    
    # 运行各种示例
    example_basic_usage()
    example_grid_density_comparison()
    example_complex_scenario()
    example_performance_tuning()
    
    print(f"\n🎉 所有示例完成!")
    print(f"   所有可视化文件都保存在 results/grid_test/ 目录中")
    print(f"   可以用浏览器打开 .html 文件查看路径规划结果")


if __name__ == "__main__":
    main()