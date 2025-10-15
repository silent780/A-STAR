# Flight3D ✈️

[![PyPI version](https://badge.fury.io/py/flight3d.svg)](https://badge.fury.io/py/flight3d)
[![Python Support](https://img.shields.io/pypi/pyversions/flight3d.svg)](https://pypi.org/project/flight3d/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Downloads](https://pepy.tech/badge/flight3d)](https://pepy.tech/project/flight3d)
[![GitHub stars](https://img.shields.io/github/stars/yourusername/flight3d.svg?style=social&label=Star)](https://github.com/yourusername/flight3d)

**Professional 3D Flight Path Planning Library** - The ultimate Python solution for aircraft route optimization with advanced A* pathfinding, interactive 3D visualization, and comprehensive no-fly zone management.

🎯 **Goal: 10,000 GitHub Stars ⭐** - Join our mission to build the best flight planning library!

## ✨ Features

- � **Advanced A* Pathfinding** - Optimized 3D pathfinding algorithm with spatial indexing
- 🌍 **Geographic Accuracy** - Real-world coordinate system support with geodesic calculations  
- 🚫 **No-Fly Zone Management** - Complex 3D polyhedral obstacle avoidance
- 📊 **Interactive Visualization** - Beautiful 3D flight paths with Plotly
- ⚡ **High Performance** - Sub-second path planning with adaptive optimization
- �️ **Professional API** - Clean, well-documented interface for production use
- 🔧 **Extensible Design** - Modular architecture for custom implementations
- ✅ **Production Ready** - Comprehensive error handling and validation
- ⚡ 低耦合模块化设计

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

```python
from pathfinder import PathFinder
from models import Aircraft, NoFlyZone, FlightMap, Coordinate
from visualizer import FlightVisualizer

# 1. 创建飞行器
aircraft_config = {
    "speed": 50,          # m/s
    "max_range": 50000,   # 米
    "max_altitude": 500   # 米
}
aircraft = Aircraft(aircraft_config)

# 2. 定义地图区域
map_bounds = (39.9, 40.0, 116.3, 116.4, 0, 500)  # (min_lat, max_lat, min_lon, max_lon, min_alt, max_alt)

# 3. 创建禁飞区
no_fly_vertices = [
    Coordinate(39.92, 116.32, 0),
    Coordinate(39.95, 116.35, 500)
    # ... 更多顶点
]
no_fly_zone = NoFlyZone(no_fly_vertices)
flight_map = FlightMap(map_bounds, [no_fly_zone])

# 4. 路径规划
start = Coordinate(39.905, 116.305, 100)
end = Coordinate(39.995, 116.395, 200)

pathfinder = PathFinder(flight_map, aircraft)
path, flight_time = pathfinder.find_path(start, end)

# 5. 可视化
visualizer = FlightVisualizer()
fig = visualizer.visualize_flight_plan(flight_map, start, end, path, [no_fly_zone])
visualizer.show()
```

## 模块结构

```
A-star/
├── __init__.py          # 包初始化
├── models.py            # 数据模型
├── pathfinder.py        # A*路径规划
├── visualizer.py        # 3D可视化
├── exceptions.py        # 异常定义
├── example.py           # 使用示例
└── requirements.txt     # 依赖包
```

## 核心类说明

### Aircraft
飞行器配置类，支持JSON配置文件加载：
- `speed`: 飞行速度 (m/s)
- `max_range`: 最大续航 (m)
- `max_altitude`: 最大飞行高度 (m)

### NoFlyZone
禁飞区类，支持多面体定义：
- `vertices`: 顶点坐标列表
- `contains()`: 检查点是否在禁飞区内

### PathFinder
路径规划器，基于A*算法：
- `find_path()`: 返回最优路径和飞行时长
- 自动避障和边界检查

### FlightVisualizer
3D可视化器：
- 地图边界显示
- 禁飞区渲染
- 飞行路径绘制
- 交互式查看

## 异常处理

- `NoPathFoundError`: 找不到有效路径
- `AircraftCapabilityError`: 飞行器能力不足
- `InvalidInputError`: 输入参数无效

## 运行示例

```bash
python example.py
```

该示例将生成一个北京区域的飞行计划，包含禁飞区避障，并保存可视化结果到 `flight_plan.html`。

## 技术特点

- **低耦合设计**: 模块间依赖最小化
- **高效算法**: 优化的A*搜索策略
- **精确计算**: 基于地理距离的真实计算
- **可扩展性**: 易于添加新的约束条件
- **直观可视化**: 3D交互式图形界面
