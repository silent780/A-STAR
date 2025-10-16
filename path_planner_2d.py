"""
Flight2D - 2D Path Planning Module
=================================

Simplified 2D path planning with visualization.
Input: start, end, grid density, polygonal no-fly zones
Output: shortest 2D path with interactive plot
"""

import sys
import os
import json
import time
import heapq
from typing import List, Tuple, Optional, Set
from dataclasses import dataclass
import numpy as np
import plotly.graph_objects as go
from math import sqrt


@dataclass
class Point2D:
    """2D point representation"""
    x: float
    y: float
    
    def distance_to(self, other: 'Point2D') -> float:
        """Calculate Euclidean distance"""
        return sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def __hash__(self):
        return hash((round(self.x, 6), round(self.y, 6)))
    
    def __eq__(self, other):
        if not isinstance(other, Point2D):
            return False
        return abs(self.x - other.x) < 1e-6 and abs(self.y - other.y) < 1e-6


@dataclass
class Polygon2D:
    """2D polygon no-fly zone"""
    vertices: List[Point2D]
    
    def contains_point(self, point: Point2D) -> bool:
        """检查点是否在多边形内 - 射线法"""
        x, y = point.x, point.y
        n = len(self.vertices)
        inside = False
        
        p1x, p1y = self.vertices[0].x, self.vertices[0].y
        for i in range(1, n + 1):
            p2x, p2y = self.vertices[i % n].x, self.vertices[i % n].y
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        
        return inside


@dataclass
class GridNode:
    """A*算法节点"""
    x: int
    y: int
    g_cost: float = float('inf')  # 从起点到当前点的实际距离
    h_cost: float = 0.0          # 从当前点到终点的启发式距离
    f_cost: float = float('inf') # g + h
    parent: Optional['GridNode'] = None
    
    def __lt__(self, other):
        return self.f_cost < other.f_cost
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return isinstance(other, GridNode) and self.x == other.x and self.y == other.y


class Visualizer2D:
    """2D path visualization using Plotly"""
    
    def plot_path(self, start: Point2D, end: Point2D, path: List[Point2D], 
                  obstacles: List[Polygon2D] = None, save_path: str = None) -> go.Figure:
        """Create 2D path visualization"""
        fig = go.Figure()
        title = "2D Path Planning"
        # 绘制禁飞区
        if obstacles:
            for i, poly in enumerate(obstacles):
                vertices = poly.vertices + [poly.vertices[0]]  # 闭合多边形
                fig.add_trace(go.Scatter(
                    x=[v.x for v in vertices],
                    y=[v.y for v in vertices],
                    fill='toself',
                    fillcolor='rgba(255, 0, 0, 0.3)',
                    line=dict(color='red', width=2),
                    name=f'No-Fly Zone {i+1}',
                    hoverinfo='name'
                ))
        
        # 绘制路径
        if path:
            fig.add_trace(go.Scatter(
                x=[p.x for p in path],
                y=[p.y for p in path],
                mode='lines+markers',
                line=dict(color='blue', width=3),
                marker=dict(size=3, color='blue'),  # 修改：点大小从默认改为3
                name='Flight Path',
                hovertemplate='(%{x:.4f}, %{y:.4f})<extra></extra>'
            ))
        
        # 绘制起点
        fig.add_trace(go.Scatter(
            x=[start.x],
            y=[start.y],
            mode='markers',
            marker=dict(size=12, color='green', symbol='circle'),  # 修改：起点从默认改为12
            name='Start',
            hovertemplate='Start: (%{x:.4f}, %{y:.4f})<extra></extra>'
        ))
        
        # 绘制终点
        fig.add_trace(go.Scatter(
            x=[end.x],
            y=[end.y],
            mode='markers',
            marker=dict(size=12, color='red', symbol='x'),  # 修改：终点从默认改为12
            name='End',
            hovertemplate='End: (%{x:.4f}, %{y:.4f})<extra></extra>'
        ))
        
        # 设置布局
        fig.update_layout(
            title=title,
            xaxis_title='X Coordinate',
            yaxis_title='Y Coordinate',
            hovermode='closest',
            showlegend=True,
            width=1200,
            height=800,
            template='plotly_dark'
        )
        
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
        
        # 🔥 保存HTML文件（无论是否找到路径）
        if save_path:
            fig.write_html(save_path)
        
        return fig


class AStarGrid2D:
    """高效的2D栅格A*路径规划算法"""
    
    def __init__(self, grid_resolution: float = 0.1):
        """
        初始化A*规划器
        
        Args:
            grid_resolution: 栅格分辨率 (越小越精确，但计算越慢)
        """
        self.grid_resolution = grid_resolution
        self.visualizer = Visualizer2D()
    
    def _world_to_grid(self, point: Point2D) -> Tuple[int, int]:
        """世界坐标转栅格坐标"""
        return (int(point.x / self.grid_resolution), 
                int(point.y / self.grid_resolution))
    
    def _grid_to_world(self, grid_x: int, grid_y: int) -> Point2D:
        """栅格坐标转世界坐标"""
        return Point2D(grid_x * self.grid_resolution, 
                       grid_y * self.grid_resolution)
    
    def _heuristic(self, node: GridNode, goal: GridNode) -> float:
        """A*启发函数 - 欧几里得距离"""
        return sqrt((node.x - goal.x)**2 + (node.y - goal.y)**2) * self.grid_resolution
    
    def _is_valid_position(self, grid_x: int, grid_y: int, 
                          obstacles: List[Polygon2D], 
                          bounds: Tuple[int, int, int, int]) -> bool:
        """检查栅格位置是否有效（不在障碍物内且在边界内）"""
        min_x, max_x, min_y, max_y = bounds
        
        # 🔥 优化：边界检查放最前面（快速失败，避免昂贵的障碍物检查）
        if grid_x < min_x or grid_x > max_x or grid_y < min_y or grid_y > max_y:
            return False
        
        # 🔥 优化：如果没有障碍物，直接返回True
        if not obstacles:
            return True
        
        # 障碍物检查
        world_point = self._grid_to_world(grid_x, grid_y)
        for obstacle in obstacles:
            if obstacle.contains_point(world_point):
                return False
        
        return True
    
    def _get_neighbors(self, node: GridNode) -> List[Tuple[int, int, float]]:
        """获取邻居节点（8方向）"""
        neighbors = []
        # 8个方向: 上下左右 + 4个对角线
        directions = [
            (-1, -1, 1.414), (-1, 0, 1.0), (-1, 1, 1.414),
            (0, -1, 1.0),                   (0, 1, 1.0),
            (1, -1, 1.414),  (1, 0, 1.0),  (1, 1, 1.414)
        ]
        
        for dx, dy, cost in directions:
            new_x, new_y = node.x + dx, node.y + dy
            neighbors.append((new_x, new_y, cost * self.grid_resolution))
        
        return neighbors
    
    def find_path(self, start: Point2D, goal: Point2D, 
                  obstacles: List[Polygon2D] = None) -> Tuple[List[Point2D], float, dict]:
        """
        使用A*算法寻找路径
        
        Returns:
            Tuple of (path, distance, stats)
        """
        start_time = time.time()
        
        if obstacles is None:
            obstacles = []
        
        # 转换为栅格坐标
        start_grid = self._world_to_grid(start)
        goal_grid = self._world_to_grid(goal)
        
        # 计算边界
        margin = int(10 / self.grid_resolution)  # 边界留白
        all_points = [start, goal]
        for obstacle in obstacles:
            all_points.extend(obstacle.vertices)
        
        min_x = int(min(p.x for p in all_points) / self.grid_resolution) - margin
        max_x = int(max(p.x for p in all_points) / self.grid_resolution) + margin
        min_y = int(min(p.y for p in all_points) / self.grid_resolution) - margin
        max_y = int(max(p.y for p in all_points) / self.grid_resolution) + margin
        bounds = (min_x, max_x, min_y, max_y)
        
        # 初始化起点和终点节点
        start_node = GridNode(start_grid[0], start_grid[1], g_cost=0.0)
        goal_node = GridNode(goal_grid[0], goal_grid[1])
        start_node.h_cost = self._heuristic(start_node, goal_node)
        start_node.f_cost = start_node.h_cost
        
        # A*搜索
        open_set = [start_node]  # 优先队列
        closed_set: Set[Tuple[int, int]] = set()
        node_dict = {(start_node.x, start_node.y): start_node}
        
        nodes_explored = 0
        
        while open_set:
            # 获取f值最小的节点
            current = heapq.heappop(open_set)
            current_pos = (current.x, current.y)
            
            # 🔥 懒惰删除：跳过已经处理过的旧节点（性能关键优化）
            if current_pos in closed_set:
                continue
            
            # 🔥 跳过已被更新的旧版本节点
            if current_pos in node_dict and node_dict[current_pos].g_cost < current.g_cost:
                continue
            
            # 到达目标
            if current_pos == goal_grid:
                path = self._reconstruct_path(current)
                total_distance = sum(
                    path[i].distance_to(path[i+1]) 
                    for i in range(len(path)-1)
                )
                
                stats = {
                    'nodes_explored': nodes_explored,
                    'planning_time': time.time() - start_time,
                    'grid_resolution': self.grid_resolution,
                    'path_length': len(path),
                    'obstacles_count': len(obstacles)
                }
                
                return path, total_distance, stats
            
            closed_set.add(current_pos)
            nodes_explored += 1
            
            # 检查邻居
            for next_x, next_y, move_cost in self._get_neighbors(current):
                next_pos = (next_x, next_y)
                
                # 跳过已探索的节点
                if next_pos in closed_set:
                    continue
                
                # 跳过无效位置
                if not self._is_valid_position(next_x, next_y, obstacles, bounds):
                    continue
                
                tentative_g = current.g_cost + move_cost
                
                # 🔥 性能优化：总是创建新节点推入堆，利用懒惰删除处理重复
                # 只有找到更好的路径时才更新
                if next_pos not in node_dict or tentative_g < node_dict[next_pos].g_cost:
                    next_node = GridNode(next_x, next_y, g_cost=tentative_g)
                    next_node.h_cost = self._heuristic(next_node, goal_node)
                    next_node.f_cost = next_node.g_cost + next_node.h_cost
                    next_node.parent = current
                    node_dict[next_pos] = next_node
                    heapq.heappush(open_set, next_node)
        
        # 未找到路径
        stats = {
            'nodes_explored': nodes_explored,
            'planning_time': time.time() - start_time,
            'grid_resolution': self.grid_resolution,
            'path_found': False
        }
        
        return [], 0.0, stats
    
    def _reconstruct_path(self, goal_node: GridNode) -> List[Point2D]:
        """重构路径"""
        path = []
        current = goal_node
        
        while current:
            world_point = self._grid_to_world(current.x, current.y)
            path.append(world_point)
            current = current.parent
        
        return list(reversed(path))


class PathPlanner2D:
    """2D路径规划主类"""
    
    def __init__(self, grid_resolution: float = 0.1):
        self.astar = AStarGrid2D(grid_resolution)
        self.visualizer = Visualizer2D()
    
    def plan_path(self, start: Point2D, end: Point2D, 
                  obstacles: List[Polygon2D] = None) -> Tuple[List[Point2D], float]:
        """规划路径"""
        path, distance, _ = self.astar.find_path(start, end, obstacles or [])
        return path, distance
    
    def plan_and_visualize(self, start: Point2D, end: Point2D, 
                          obstacles: List[Polygon2D] = None,
                          save_html: str = None) -> Tuple[List[Point2D], float, go.Figure]:
        """规划路径并可视化"""
        path, distance, stats = self.astar.find_path(start, end, obstacles or [])
        
        # 🔥 修改：无论是否找到路径，都生成可视化
        fig = self.visualizer.plot_path(start, end, path, obstacles, save_html)
        
        # 添加统计信息到图标题
        if stats:
            if path:
                title = f"2D Path Planning - {len(path)} waypoints, {stats['nodes_explored']} nodes explored, {stats['planning_time']:.3f}s"
            else:
                # 🔥 未找到路径时显示失败信息
                title = f"⚠️ No Path Found - {stats['nodes_explored']} nodes explored, {stats['planning_time']:.3f}s"
            fig.update_layout(title=title)
        
        return path, distance, fig


def quick_plan_2d(start_xy: Tuple[float, float],
                  end_xy: Tuple[float, float],
                  grid_density: float = 0.01,
                  obstacles: List[List[Tuple[float, float]]] = None,
                  aircraft_config: dict = None,
                  visualize: bool = True,
                  save_html: str = None) -> dict:
    """
    Convenient function for 2D path planning with visualization
    
    Args:
        start_xy: Starting point (x, y)
        end_xy: Ending point (x, y)
        grid_density: Grid resolution
        obstacles: List of polygons, each polygon is list of (x,y) points
        aircraft_config: Custom aircraft configuration (optional)
        visualize: Whether to create visualization (default: True)
        save_html: HTML file path to save visualization (optional)
        
    Returns:
        Dictionary with path, metrics, and optional figure
    """
    # Convert inputs
    start = Point2D(*start_xy)
    end = Point2D(*end_xy)
    
    poly_obstacles = []
    if obstacles:
        for obstacle in obstacles:
            vertices = [Point2D(x, y) for x, y in obstacle]
            poly_obstacles.append(Polygon2D(vertices))
    
    # Plan path using new A* algorithm
    planner = PathPlanner2D(grid_resolution=grid_density)
    
    if visualize:
        path, distance, fig = planner.plan_and_visualize(start, end, poly_obstacles, save_html)
    else:
        path, distance = planner.plan_path(start, end, poly_obstacles)
        fig = None
    
    # Calculate metrics
    direct_distance = start.distance_to(end)
    efficiency = (direct_distance / distance * 100) if distance > 0 else 100
    
    result = {
        'path': [(p.x, p.y) for p in path],
        'waypoints': len(path),
        'total_distance': round(distance, 6),
        'direct_distance': round(direct_distance, 6),
        'efficiency_percent': round(efficiency, 1),
        'grid_density': grid_density,
        'obstacles_count': len(poly_obstacles) if poly_obstacles else 0
    }
    
    if visualize:
        result['figure'] = fig
    
    return result


def run_test_cases():
    """Run test cases with visualization"""
    os.makedirs('results/grid_test', exist_ok=True)
    os.makedirs('results/json', exist_ok=True)
    
    # Test case 1: Simple path
    result1 = quick_plan_2d(
        start_xy=(0, 0),
        end_xy=(10, 10),
        grid_density=0.2,
        save_html="results/grid_test/2d_test_simple.html"
    )
    
    # Test case 2: Single obstacle
    obstacle_rect = [(3, 3), (7, 3), (7, 7), (3, 7)]
    result2 = quick_plan_2d(
        start_xy=(0, 0),
        end_xy=(10, 10),
        grid_density=0.2,
        obstacles=[obstacle_rect],
        save_html="results/grid_test/2d_test_single_obstacle.html"
    )
    
    # Test case 3: Multiple obstacles
    obstacle1 = [(2, 2), (4, 2), (4, 4), (2, 4)]
    obstacle2 = [(6, 6), (8, 6), (8, 8), (6, 8)]
    result3 = quick_plan_2d(
        start_xy=(0, 0),
        end_xy=(10, 10),
        grid_density=0.2,
        obstacles=[obstacle1, obstacle2],
        save_html="results/grid_test/2d_test_multiple_obstacles.html"
    )
    
    # Output results
    print("2D Path Planning Test Results:")
    print("-" * 40)
    for name, result in [('Simple', result1), ('Single Obstacle', result2), ('Multiple Obstacles', result3)]:
        print(f"{name}: {result['waypoints']} waypoints, {result['total_distance']:.3f} distance, {result['efficiency_percent']:.1f}% efficiency")
    
    return [result1, result2, result3]


def test_grid_density():
    """测试不同网格密度的算法性能和精度"""
    # 创建输出目录
    os.makedirs('results/grid_test', exist_ok=True)
    
    print("=" * 60)
    print("网格密度测试 - 精度vs性能分析")
    print("=" * 60)
    
    # 测试场景: 和debug脚本相同的场景
    start_xy = (0, 0)
    end_xy = (8, 8)
    obstacle = [(2, 2), (6, 2), (6, 6), (2, 6)]  # 中心大障碍物
    
    # 测试不同网格密度
    test_densities = [0.5, 0.2, 0.1, 0.05, 0.02]
    results = []
    
    print(f"测试场景: 起点{start_xy} -> 终点{end_xy}")
    print(f"障碍物: {obstacle}")
    print()
    
    for density in test_densities:
        print(f"🔍 测试网格密度: {density}")
        print("-" * 40)
        
        start_time = time.time()
        
        try:
            result = quick_plan_2d(
                start_xy=start_xy,
                end_xy=end_xy,
                grid_density=density,
                obstacles=[obstacle],
                save_html=f"results/grid_test/grid_density_{density}.html"
            )
            
            # 验证路径是否避开障碍物
            collision_count = 0
            for point in result['path']:
                if point_in_polygon(point, obstacle):
                    collision_count += 1
            
            result['collision_count'] = collision_count
            result['is_valid'] = collision_count == 0
            
            print(f"✅ 网格密度 {density} 结果:")
            print(f"   路径点数: {result['waypoints']}")
            print(f"   总距离: {result['total_distance']:.3f}")
            print(f"   效率: {result['efficiency_percent']:.1f}%")
            print(f"   碰撞点数: {collision_count}")
            print(f"   路径有效: {'是' if result['is_valid'] else '否'}")
            print(f"   可视化: results/grid_test/grid_density_{density}.html")
            
            results.append(result)
            
        except Exception as e:
            print(f"❌ 计算出错: {str(e)}")
            results.append({
                'grid_density': density,
                'error': str(e),
                'is_valid': False
            })
        
        print()
    
    # 输出汇总分析
    print("=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    print(f"{'密度':<8} {'路径点':<8} {'距离':<10} {'效率%':<8} {'碰撞':<6} {'有效':<6}")
    print("-" * 50)
    
    valid_results = []
    for result in results:
        if 'error' not in result:
            is_valid = result['is_valid']
            collision = result['collision_count']
            print(f"{result['grid_density']:<8} {result['waypoints']:<8} {result['total_distance']:<10.3f} "
                  f"{result['efficiency_percent']:<8.1f} {collision:<6} {'✅' if is_valid else '❌':<6}")
            if is_valid:
                valid_results.append(result)
        else:
            print(f"{result['grid_density']:<8} {'ERROR':<8}")
    
    print(f"\n📊 分析结果:")
    if valid_results:
        # 找出最优配置
        best_efficiency = max(valid_results, key=lambda x: x['efficiency_percent'])
        most_precise = min(valid_results, key=lambda x: x['waypoints'])
        
        print(f"   🏆 最高效率: 密度 {best_efficiency['grid_density']} (效率 {best_efficiency['efficiency_percent']:.1f}%)")
        print(f"   🎯 最精确路径: 密度 {most_precise['grid_density']} ({most_precise['waypoints']} 个路径点)")
        
        # 推荐配置
        for r in valid_results:
            if r['efficiency_percent'] > 85 and r['waypoints'] < 50:
                print(f"   💡 推荐配置: 密度 {r['grid_density']} (平衡精度和效率)")
                break
    else:
        print("   ❌ 所有测试都失败了！")
    
    print(f"\n📁 所有可视化文件已保存到: results/grid_test/")
    
    return results


def point_in_polygon(point, polygon):
    """检查点是否在多边形内 - 从debug脚本复制的正确实现"""
    x, y = point
    n = len(polygon)
    inside = False
    
    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    
    return inside


def main():
    """主函数 - 演示基本功能"""
    # 创建结果目录
    os.makedirs('results/grid_test', exist_ok=True)
    
    print("🚁 2D路径规划演示 (使用新的A*算法)")
    print("=" * 50)
    
    # 使用和debug脚本相同的测试用例
    result = quick_plan_2d(
        start_xy=(0, 0),
        end_xy=(8, 8),
        grid_density=0.1,
        obstacles=[[(2, 2), (6, 2), (6, 6), (2, 6)]],  # 注意：obstacles是列表的列表
        save_html="results/grid_test/demo_result.html"
    )
    
    print(f"✅ 演示完成!")
    print(f"   起点: (0, 0)")
    print(f"   终点: (8, 8)")
    print(f"   障碍物: [(2,2), (6,2), (6,6), (2,6)]")
    print(f"   路径点数: {result['waypoints']}")
    print(f"   总距离: {result['total_distance']:.3f}")
    print(f"   直线距离: {result['direct_distance']:.3f}")
    print(f"   效率: {result['efficiency_percent']:.1f}%")
    print(f"   可视化已保存: results/grid_test/demo_result.html")
    
    print(f"\n💡 使用说明:")
    print(f"   - 运行 test_grid_density() 来测试不同网格密度")
    print(f"   - 运行 run_test_cases() 来运行完整测试套件")
    print(f"   - 调节 grid_density 参数来平衡精度和性能:")
    print(f"     * 0.5-1.0: 粗糙网格，快速计算，适合实时应用")
    print(f"     * 0.1-0.2: 中等精度，平衡性能，一般应用推荐")
    print(f"     * 0.02-0.05: 高精度，计算较慢，适合离线规划")


if __name__ == "__main__":
    main()
    
    # 取消注释下面这行来运行网格密度测试
    # test_grid_density()