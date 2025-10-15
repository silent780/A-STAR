"""A*路径规划算法实现"""

import heapq
from typing import List, Tuple, Optional, Set
import numpy as np
from .models import Coordinate, Aircraft, FlightMap
from ..exceptions import NoPathFoundError, AircraftCapabilityError

class Node:
    """A*算法节点"""
    
    def __init__(self, coord: Coordinate, g_cost: float = 0, h_cost: float = 0, parent: Optional['Node'] = None):
        self.coord = coord
        self.g_cost = g_cost  # 起点到当前点的实际代价
        self.h_cost = h_cost  # 启发式代价
        self.f_cost = g_cost + h_cost  # 总代价
        self.parent = parent
    
    def __lt__(self, other):
        return self.f_cost < other.f_cost
    
    def __eq__(self, other):
        if not isinstance(other, Node):
            return False
        return (abs(self.coord.lat - other.coord.lat) < 1e-6 and
                abs(self.coord.lon - other.coord.lon) < 1e-6 and
                abs(self.coord.alt - other.coord.alt) < 1e-2)
    
    def __hash__(self):
        return hash((round(self.coord.lat, 6), round(self.coord.lon, 6), round(self.coord.alt, 2)))

class PathFinder:
    """路径规划器"""
    
    def __init__(self, flight_map: FlightMap, aircraft: Aircraft):
        self.flight_map = flight_map
        self.aircraft = aircraft
        # 优化网格分辨率 - 根据地图大小自适应
        bounds = flight_map.get_bounds()
        map_size = max(bounds[1] - bounds[0], bounds[3] - bounds[2])
        self.grid_resolution = max(0.002, map_size / 100)  # 增加网格大小以提高搜索效率
        self.alt_resolution = max(50, (bounds[5] - bounds[4]) / 15)  # 增加高度步长
        self.max_iterations = 10000  # 增加最大迭代次数
    
    def find_path(self, start: Coordinate, end: Coordinate) -> Tuple[List[Coordinate], float]:
        """
        寻找最优路径
        返回: (路径坐标列表, 预计飞行时长)
        """
        # 验证输入
        self._validate_inputs(start, end)
        
        # 执行A*算法
        path_nodes = self._astar(start, end)
        if not path_nodes:
            raise NoPathFoundError("无法找到有效飞行路径")
        
        # 转换为坐标列表并计算飞行时长
        path_coords = [node.coord for node in path_nodes]
        flight_time = self._calculate_flight_time(path_coords)
        
        return path_coords, flight_time
    
    def _validate_inputs(self, start: Coordinate, end: Coordinate):
        """验证输入参数"""
        if not self.flight_map.is_valid_coordinate(start):
            raise AircraftCapabilityError("起点位置无效或在禁飞区内")
        
        if not self.flight_map.is_valid_coordinate(end):
            raise AircraftCapabilityError("终点位置无效或在禁飞区内")
        
        if start.alt > self.aircraft.max_altitude or end.alt > self.aircraft.max_altitude:
            raise AircraftCapabilityError("起点或终点高度超过飞行器最大飞行高度")
        
        direct_distance = start.distance_to(end)
        if direct_distance > self.aircraft.max_range:
            raise AircraftCapabilityError("直线距离超过飞行器最大续航")
    
    def _astar(self, start: Coordinate, end: Coordinate) -> Optional[List[Node]]:
        """A*算法核心实现 - 优化版本"""
        start_node = Node(start, 0, self._heuristic(start, end))
        end_node = Node(end)
        
        open_set = []
        heapq.heappush(open_set, start_node)
        closed_set: Set[Node] = set()
        open_dict = {start_node: start_node}
        
        iterations = 0
        
        while open_set and iterations < self.max_iterations:
            iterations += 1
            current = heapq.heappop(open_set)
            if current in open_dict:
                del open_dict[current]
            
            # 提前终止条件：接近目标
            if current.coord.distance_to(end) < self.grid_resolution * 111000 * 3:  # 转换为米
                # 构建到终点的直接路径
                final_node = Node(end, current.g_cost + current.coord.distance_to(end), 0, current)
                return self._reconstruct_path(final_node)
            
            closed_set.add(current)
            
            # 优化邻居生成 - 减少搜索方向
            for neighbor in self._get_optimized_neighbors(current, end):
                if neighbor in closed_set:
                    continue
                
                if neighbor not in open_dict or neighbor.g_cost < open_dict[neighbor].g_cost:
                    neighbor.parent = current
                    if neighbor not in open_dict:
                        heapq.heappush(open_set, neighbor)
                        open_dict[neighbor] = neighbor
        
        print(f"搜索迭代次数: {iterations}")
        return None
    
    def _get_optimized_neighbors(self, node: Node, end: Coordinate) -> List[Node]:
        """获取优化的邻居节点 - 启发式方向搜索"""
        neighbors = []
        coord = node.coord
        
        # 计算到目标的方向向量
        target_dir = np.array([end.lat - coord.lat, end.lon - coord.lon, end.alt - coord.alt])
        target_norm = np.linalg.norm(target_dir)
        if target_norm > 0:
            target_dir = target_dir / target_norm
        
        # 主要搜索方向（朝向目标）
        primary_directions = [
            (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
            (1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0)
        ]
        
        # 根据到目标的距离选择搜索策略
        distance_to_target = coord.distance_to(end)
        if distance_to_target > 5000:  # 远距离：更激进的搜索
            step_multiplier = 3
        elif distance_to_target > 1000:  # 中距离
            step_multiplier = 2
        else:  # 近距离：精细搜索
            step_multiplier = 1
        
        for dx, dy, dz in primary_directions:
            new_lat = coord.lat + dx * self.grid_resolution * step_multiplier
            new_lon = coord.lon + dy * self.grid_resolution * step_multiplier
            new_alt = coord.alt + dz * self.alt_resolution * step_multiplier
            
            new_coord = Coordinate(new_lat, new_lon, new_alt)
            
            if self.flight_map.is_valid_coordinate(new_coord):
                distance = coord.distance_to(new_coord)
                g_cost = node.g_cost + distance
                h_cost = self._heuristic(new_coord, end)
                neighbors.append(Node(new_coord, g_cost, h_cost))
        
        return neighbors
    
    def _heuristic(self, coord1: Coordinate, coord2: Coordinate) -> float:
        """改进的启发式函数"""
        # 使用欧几里得距离作为启发式，稍微放大以加快收敛
        distance = coord1.distance_to(coord2)
        return distance * 1.1  # 轻微放大启发式值
    
    def _reconstruct_path(self, node: Node) -> List[Node]:
        """重构路径"""
        path = []
        current = node
        while current:
            path.append(current)
            current = current.parent
        return path[::-1]
    
    def _calculate_flight_time(self, path: List[Coordinate]) -> float:
        """计算飞行时长(秒)"""
        total_distance = 0
        for i in range(1, len(path)):
            total_distance += path[i-1].distance_to(path[i])
        return total_distance / self.aircraft.speed
