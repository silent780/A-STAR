# Flask API 路径规划服务

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements_api.txt
```

### 2. 启动API服务
```bash
python flight_api.py
```

### 3. 测试API
```bash
python test_api.py
```

## 📡 API接口文档

### 基本信息
- **服务地址**: `http://localhost:5000`
- **内容类型**: `application/json`
- **字符编码**: UTF-8

### 接口列表

#### 1. 路径规划接口
**POST** `/path_planning`

**请求格式:**
```json
{
    "start_point": {
        "lat": 39.9042,    // 起点纬度
        "lon": 116.4074    // 起点经度
    },
    "end_point": {
        "lat": 40.0583,    // 终点纬度  
        "lon": 116.6014    // 终点经度
    },
    "aircraft": {
        "speed": 200,      // 飞行速度 (km/h)
        "max_range": 1000  // 最大续航 (km)
    },
    "grid_density": 0.1,   // 可选：网格密度 (0-1, 默认0.1)
    "no_fly_zones": [      // 可选：禁飞区列表
        [
            {"lat": 39.95, "lon": 116.45},
            {"lat": 39.96, "lon": 116.46}, 
            {"lat": 39.97, "lon": 116.45}
        ]
    ]
}
```

**返回格式:**
```json
{
    "success": true,
    "path": {
        "waypoints": [
            {"lat": 39.9042, "lon": 116.4074},
            {"lat": 39.9100, "lon": 116.4200},
            // ... 更多航点
        ],
        "total_waypoints": 25
    },
    "metrics": {
        "total_distance_km": 45.672,
        "direct_distance_km": 42.183,
        "detour_distance_km": 3.489,
        "efficiency_percent": 92.4,
        "planning_time_seconds": 0.156,
        "nodes_explored": 1247
    },
    "flight_info": {
        "flight_time_hours": 0.23,
        "flight_time_minutes": 13.7,
        "aircraft_speed_kmh": 200
    },
    "range_check": {
        "feasible": true,
        "range_utilization": 4.6,
        "remaining_range": 954.328
    },
    "algorithm_info": {
        "grid_resolution": 0.1,
        "obstacles_count": 1,
        "algorithm": "A* Grid-based"
    }
}
```

#### 2. 健康检查接口
**GET** `/health`

**返回:**
```json
{
    "status": "healthy",
    "service": "2D路径规划API",
    "version": "1.0.0",
    "timestamp": 1697123456.789
}
```

#### 3. API信息接口
**GET** `/api_info`

返回API详细信息和使用说明。

## 🛠️ 参数说明

### 网格密度 (grid_density)
控制路径规划精度和计算速度的平衡：

| 值 | 精度 | 速度 | 适用场景 |
|---|---|---|---|
| 0.5-1.0 | 粗糙 | 很快 | 实时导航 |
| 0.2-0.5 | 中等 | 快 | 在线规划 |
| 0.1-0.2 | 良好 | 中等 | **推荐配置** |
| 0.05-0.1 | 精确 | 慢 | 离线规划 |
| < 0.05 | 极精确 | 很慢 | 科研应用 |

### 禁飞区格式
支持两种格式：

**经纬度格式:**
```json
[
    {"lat": 39.95, "lon": 116.45},
    {"lat": 39.96, "lon": 116.46}
]
```

**数组格式:**
```json
[
    [116.45, 39.95],  // [经度, 纬度]
    [116.46, 39.96]
]
```

## 📋 使用示例

### Python示例
```python
import requests

# API请求
data = {
    "start_point": {"lat": 39.9042, "lon": 116.4074},
    "end_point": {"lat": 40.0583, "lon": 116.6014},
    "aircraft": {"speed": 200, "max_range": 1000},
    "grid_density": 0.1
}

response = requests.post(
    'http://localhost:5000/path_planning',
    json=data
)

result = response.json()
if result['success']:
    print(f"规划成功！航点数：{result['path']['total_waypoints']}")
    print(f"总距离：{result['metrics']['total_distance_km']} km")
else:
    print(f"规划失败：{result['error']}")
```

### JavaScript示例
```javascript
const data = {
    start_point: {lat: 39.9042, lon: 116.4074},
    end_point: {lat: 40.0583, lon: 116.6014},
    aircraft: {speed: 200, max_range: 1000},
    grid_density: 0.1
};

fetch('http://localhost:5000/path_planning', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
})
.then(response => response.json())
.then(result => {
    if (result.success) {
        console.log(`规划成功！航点数：${result.path.total_waypoints}`);
        console.log(`总距离：${result.metrics.total_distance_km} km`);
    } else {
        console.log(`规划失败：${result.error}`);
    }
});
```

### cURL示例
```bash
curl -X POST http://localhost:5000/path_planning \
  -H "Content-Type: application/json" \
  -d '{
    "start_point": {"lat": 39.9042, "lon": 116.4074},
    "end_point": {"lat": 40.0583, "lon": 116.6014},
    "aircraft": {"speed": 200, "max_range": 1000},
    "grid_density": 0.1
  }'
```

## 🚫 错误处理

### 常见错误码

| 错误码 | 说明 | 解决方案 |
|-------|------|----------|
| 400 | 参数错误 | 检查请求格式和必需参数 |
| 404 | 未找到路径 | 检查起终点和禁飞区设置 |
| 500 | 服务器错误 | 检查服务器日志 |

### 错误响应格式
```json
{
    "success": false,
    "error": "错误描述信息",
    "error_type": "ValueError"
}
```

## ⚡ 性能优化建议

1. **网格密度选择**：
   - 实时应用使用 0.3-0.5
   - 一般应用使用 0.1-0.2
   - 高精度应用使用 0.05-0.1

2. **减少禁飞区复杂度**：
   - 简化多边形顶点数量
   - 合并相邻的小禁飞区

3. **缓存策略**：
   - 对相同参数的请求可以实现缓存
   - 预计算常用路线

## 🔧 部署建议

### 生产环境部署
```python
# 使用Gunicorn部署
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 flight_api:app
```

### Docker部署
```dockerfile
FROM python:3.9-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements_api.txt
EXPOSE 5000
CMD ["python", "flight_api.py"]
```

## 📊 监控指标

API自动记录以下指标：
- 请求处理时间
- 路径规划计算时间  
- 探索节点数量
- 成功/失败率
- 续航可行性统计

## 🤝 技术支持

如有问题，请检查：
1. 依赖包是否正确安装
2. 输入参数格式是否正确
3. 禁飞区是否形成有效多边形
4. 网格密度是否合理