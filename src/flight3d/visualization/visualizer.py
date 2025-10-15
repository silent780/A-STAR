"""三维可视化模块"""

import plotly.graph_objects as go
import plotly.express as px
from typing import List
import numpy as np
from ..core.models import Coordinate, FlightMap, NoFlyZone

class FlightVisualizer:
    """飞行路径可视化器"""
    
    def __init__(self):
        self.fig = None
    
    def visualize_flight_plan(self, 
                            flight_map: FlightMap,
                            start: Coordinate,
                            end: Coordinate,
                            path: List[Coordinate] = None,
                            no_fly_zones: List[NoFlyZone] = None) -> go.Figure:
        """
        可视化飞行计划
        """
        self.fig = go.Figure()
        
        # 绘制地图边界
        self._add_map_bounds(flight_map)
        
        # 绘制禁飞区
        if no_fly_zones:
            for zone in no_fly_zones:
                self._add_no_fly_zone(zone)
        
        # 绘制起点和终点
        self._add_waypoint(start, "Start", "green", size=12)
        self._add_waypoint(end, "End", "red", size=12)
        
        # 绘制飞行路径
        if path:
            self._add_flight_path(path)
        
        # 设置布局
        self._setup_layout(flight_map)
        
        return self.fig
    
    def _add_map_bounds(self, flight_map: FlightMap):
        """添加地图边界框"""
        bounds = flight_map.get_bounds()
        min_lat, max_lat, min_lon, max_lon, min_alt, max_alt = bounds
        
        # 创建边界框的8个顶点
        vertices = [
            [min_lat, min_lon, min_alt], [max_lat, min_lon, min_alt],
            [max_lat, max_lon, min_alt], [min_lat, max_lon, min_alt],
            [min_lat, min_lon, max_alt], [max_lat, min_lon, max_alt],
            [max_lat, max_lon, max_alt], [min_lat, max_lon, max_alt]
        ]
        
        # 边界框的12条边
        edges = [
            [0, 1], [1, 2], [2, 3], [3, 0],  # 底面
            [4, 5], [5, 6], [6, 7], [7, 4],  # 顶面
            [0, 4], [1, 5], [2, 6], [3, 7]   # 垂直边
        ]
        
        for edge in edges:
            start_vertex = vertices[edge[0]]
            end_vertex = vertices[edge[1]]
            
            self.fig.add_trace(go.Scatter3d(
                x=[start_vertex[0], end_vertex[0]],
                y=[start_vertex[1], end_vertex[1]],
                z=[start_vertex[2], end_vertex[2]],
                mode='lines',
                line=dict(color='gray', width=2),
                name='Map Boundary',
                showlegend=False
            ))
    
    def _add_no_fly_zone(self, zone: NoFlyZone):
        """添加禁飞区"""
        if len(zone.vertices) < 4:
            return
        
        # 创建真正的多面体禁飞区
        self._create_polyhedron(zone)
    
    def _create_polyhedron(self, zone: NoFlyZone):
        """创建多面体禁飞区"""
        # 构建立方体的8个顶点
        vertices = [
            [zone.min_lat, zone.min_lon, zone.min_alt],  # 0: 底面左前
            [zone.max_lat, zone.min_lon, zone.min_alt],  # 1: 底面右前
            [zone.max_lat, zone.max_lon, zone.min_alt],  # 2: 底面右后
            [zone.min_lat, zone.max_lon, zone.min_alt],  # 3: 底面左后
            [zone.min_lat, zone.min_lon, zone.max_alt],  # 4: 顶面左前
            [zone.max_lat, zone.min_lon, zone.max_alt],  # 5: 顶面右前
            [zone.max_lat, zone.max_lon, zone.max_alt],  # 6: 顶面右后
            [zone.min_lat, zone.max_lon, zone.max_alt],  # 7: 顶面左后
        ]
        
        x, y, z = zip(*vertices)
        
        # 正确定义立方体的12个三角面（每个面2个三角形）
        # 底面 (z = min_alt)
        i = [0, 0, 1, 1, 2, 2, 3, 3,  # 底面
             4, 4, 5, 5, 6, 6, 7, 7,  # 顶面
             0, 0, 1, 1, 2, 2, 3, 3]  # 侧面
        j = [1, 3, 2, 0, 3, 1, 0, 2,  # 底面
             5, 7, 6, 4, 7, 5, 4, 6,  # 顶面  
             4, 1, 5, 2, 6, 3, 7, 0]  # 侧面
        k = [2, 2, 3, 3, 0, 0, 1, 1,  # 底面
             6, 6, 7, 7, 4, 4, 5, 5,  # 顶面
             5, 4, 6, 5, 7, 6, 4, 7]  # 侧面
        
        # 添加半透明的多面体
        self.fig.add_trace(go.Mesh3d(
            x=x, y=y, z=z,
            i=i, j=j, k=k,
            color='red',
            opacity=0.3,
            name='No-Fly Zone',
            showlegend=True,
            hovertemplate='No-Fly Zone<br>Lat: %{x:.6f}<br>Lon: %{y:.6f}<br>Alt: %{z:.0f}m<extra></extra>',
            flatshading=True
        ))
        
        # 添加禁飞区边框线条
        edges = [
            [0, 1], [1, 2], [2, 3], [3, 0],  # 底面
            [4, 5], [5, 6], [6, 7], [7, 4],  # 顶面
            [0, 4], [1, 5], [2, 6], [3, 7]   # 垂直边
        ]
        
        for edge in edges:
            start_vertex = vertices[edge[0]]
            end_vertex = vertices[edge[1]]
            
            self.fig.add_trace(go.Scatter3d(
                x=[start_vertex[0], end_vertex[0]],
                y=[start_vertex[1], end_vertex[1]],
                z=[start_vertex[2], end_vertex[2]],
                mode='lines',
                line=dict(color='darkred', width=2),
                showlegend=False,
                hoverinfo='skip'
            ))
    
    def _add_waypoint(self, coord: Coordinate, name: str, color: str, size: int = 8):
        """添加航点"""
        self.fig.add_trace(go.Scatter3d(
            x=[coord.lat],
            y=[coord.lon],
            z=[coord.alt],
            mode='markers',
            marker=dict(
                size=size,
                color=color,
                symbol='diamond'
            ),
            name=name,
            text=[f"{name}: ({coord.lat:.6f}, {coord.lon:.6f}, {coord.alt:.0f}m)"],
            hoverinfo='text'
        ))
    
    def _add_flight_path(self, path: List[Coordinate]):
        """添加飞行路径"""
        if len(path) < 2:
            return
        
        lats = [coord.lat for coord in path]
        lons = [coord.lon for coord in path]
        alts = [coord.alt for coord in path]
        
        # 主飞行路径线
        self.fig.add_trace(go.Scatter3d(
            x=lats,
            y=lons,
            z=alts,
            mode='lines+markers',
            line=dict(
                color='blue',
                width=6
            ),
            marker=dict(
                size=3, 
                color='blue'
            ),
            name='Flight Path',
            hovertemplate='Path Point %{pointNumber}<br>Lat: %{x:.6f}<br>Lon: %{y:.6f}<br>Alt: %{z:.0f}m<extra></extra>'
        ))
        
        # 添加路径点标记（每隔几个点显示一个）
        step = max(1, len(path) // 10)
        for i in range(0, len(path), step):
            coord = path[i]
            self.fig.add_trace(go.Scatter3d(
                x=[coord.lat],
                y=[coord.lon],
                z=[coord.alt],
                mode='markers',
                marker=dict(
                    size=6,
                    color='lightblue',
                    symbol='circle'
                ),
                name=f'Waypoint {i}',
                showlegend=False,
                hovertemplate=f'Waypoint {i}<br>Lat: %{{x:.6f}}<br>Lon: %{{y:.6f}}<br>Alt: %{{z:.0f}}m<extra></extra>'
            ))
        
        # 添加简单的方向指示（不使用Cone）
        self._add_simple_direction_markers(path)
    
    def _add_simple_direction_markers(self, path: List[Coordinate]):
        """添加简单的方向标记"""
        if len(path) < 2:
            return
            
        # 每隔几个点添加方向标记
        interval = max(1, len(path) // 5)
        
        for i in range(0, len(path) - 1, interval):
            if i + 1 < len(path):
                start = path[i]
                end = path[i + 1]
                
                # 计算中点和方向向量
                mid_lat = (start.lat + end.lat) / 2
                mid_lon = (start.lon + end.lon) / 2  
                mid_alt = (start.alt + end.alt) / 2
                
                # 添加小箭头线段表示方向
                arrow_length = 0.001  # 箭头长度
                dx = end.lat - start.lat
                dy = end.lon - start.lon
                dz = end.alt - start.alt
                
                # 归一化方向向量
                length = np.sqrt(dx**2 + dy**2 + dz**2)
                if length > 0:
                    dx, dy, dz = dx/length, dy/length, dz/length
                    
                    # 箭头主线
                    self.fig.add_trace(go.Scatter3d(
                        x=[mid_lat, mid_lat + dx * arrow_length],
                        y=[mid_lon, mid_lon + dy * arrow_length],
                        z=[mid_alt, mid_alt + dz * arrow_length],
                        mode='lines',
                        line=dict(color='orange', width=4),
                        showlegend=False,
                        hoverinfo='skip'
                    ))
    
    def _setup_layout(self, flight_map: FlightMap):
        """设置图形布局"""
        bounds = flight_map.get_bounds()
        
        self.fig.update_layout(
            title=dict(
                text="3D Flight Path Planning",
                font=dict(size=20, color='darkblue'),
                x=0.5
            ),
            scene=dict(
                xaxis_title="Latitude (°)",
                yaxis_title="Longitude (°)",
                zaxis_title="Altitude (m)",
                xaxis=dict(
                    range=[bounds[0], bounds[1]],
                    backgroundcolor="lightgray",
                    gridcolor="white",
                    showbackground=True
                ),
                yaxis=dict(
                    range=[bounds[2], bounds[3]],
                    backgroundcolor="lightgray", 
                    gridcolor="white",
                    showbackground=True
                ),
                zaxis=dict(
                    range=[bounds[4], bounds[5]],
                    backgroundcolor="lightblue",
                    gridcolor="white",
                    showbackground=True
                ),
                camera=dict(
                    eye=dict(x=1.8, y=1.8, z=1.2),
                    center=dict(x=0, y=0, z=0)
                ),
                aspectmode='cube'
            ),
            width=1200,
            height=900,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left", 
                x=0.01,
                bgcolor="rgba(255,255,255,0.8)"
            ),
            margin=dict(l=0, r=0, t=50, b=0)
        )
    
    def show(self):
        """显示图形"""
        if self.fig:
            self.fig.show()
    
    def save(self, filename: str):
        """保存图形"""
        if self.fig:
            self.fig.write_html(filename)
