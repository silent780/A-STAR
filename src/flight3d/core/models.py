"""数据模型定义"""

import json
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass
import numpy as np
from ..exceptions import InvalidInputError

@dataclass
class Coordinate:
    """地理坐标点"""
    lat: float  # 纬度
    lon: float  # 经度
    alt: float  # 高度(米)
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.lat, self.lon, self.alt)
    
    def to_dict(self) -> Dict[str, float]:
        """转换为字典格式"""
        return {"latitude": self.lat, "longitude": self.lon, "altitude": self.alt}
    
    def distance_to(self, other: 'Coordinate') -> float:
        """计算到另一坐标的距离(米)"""
        from geopy.distance import geodesic
        ground_dist = geodesic((self.lat, self.lon), (other.lat, other.lon)).meters
        alt_diff = abs(self.alt - other.alt)
        return np.sqrt(ground_dist**2 + alt_diff**2)

class Aircraft:
    """飞行器配置"""
    
    def __init__(self, config: Dict[str, Any]):
        self.speed = config.get('speed', 50)  # m/s
        self.max_range = config.get('max_range', 100000)  # 米
        self.max_altitude = config.get('max_altitude', 500)  # 米
        self._validate()
    
    def _validate(self):
        if self.speed <= 0:
            raise InvalidInputError("飞行速度必须大于0")
        if self.max_range <= 0:
            raise InvalidInputError("最大续航必须大于0")
        if self.max_altitude <= 0:
            raise InvalidInputError("最大飞行高度必须大于0")
    
    @classmethod
    def from_json_file(cls, file_path: str) -> 'Aircraft':
        """从JSON文件加载配置"""
        with open(file_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return cls(config)

class NoFlyZone:
    """禁飞区"""
    
    def __init__(self, vertices: List[Coordinate]):
        if len(vertices) < 4:
            raise InvalidInputError("禁飞区至少需要4个顶点构成多面体")
        self.vertices = vertices
        self._build_bounds()
    
    def _build_bounds(self):
        """构建边界框"""
        lats = [v.lat for v in self.vertices]
        lons = [v.lon for v in self.vertices]
        alts = [v.alt for v in self.vertices]
        
        self.min_lat, self.max_lat = min(lats), max(lats)
        self.min_lon, self.max_lon = min(lons), max(lons)
        self.min_alt, self.max_alt = min(alts), max(alts)
    
    def contains(self, coord: Coordinate) -> bool:
        """检查坐标是否在禁飞区内"""
        # 简化判断：使用边界框
        return (self.min_lat <= coord.lat <= self.max_lat and
                self.min_lon <= coord.lon <= self.max_lon and
                self.min_alt <= coord.alt <= self.max_alt)

class FlightMap:
    """飞行地图"""
    
    def __init__(self, bounds: Tuple[float, float, float, float, float, float],
                 no_fly_zones: List[NoFlyZone] = None):
        """
        bounds: (min_lat, max_lat, min_lon, max_lon, min_alt, max_alt)
        """
        self.min_lat, self.max_lat = bounds[0], bounds[1]
        self.min_lon, self.max_lon = bounds[2], bounds[3]
        self.min_alt, self.max_alt = bounds[4], bounds[5]
        self.no_fly_zones = no_fly_zones or []
        self._validate_bounds()
    
    def _validate_bounds(self):
        if self.min_lat >= self.max_lat or self.min_lon >= self.max_lon:
            raise InvalidInputError("地图边界设置错误")
        if self.min_alt >= self.max_alt:
            raise InvalidInputError("高度范围设置错误")
    
    def is_valid_coordinate(self, coord: Coordinate) -> bool:
        """检查坐标是否在地图范围内且不在禁飞区"""
        if not (self.min_lat <= coord.lat <= self.max_lat and
                self.min_lon <= coord.lon <= self.max_lon and
                self.min_alt <= coord.alt <= self.max_alt):
            return False
        
        return not any(zone.contains(coord) for zone in self.no_fly_zones)
    
    def get_bounds(self) -> Tuple[float, float, float, float, float, float]:
        return (self.min_lat, self.max_lat, self.min_lon, 
                self.max_lon, self.min_alt, self.max_alt)
