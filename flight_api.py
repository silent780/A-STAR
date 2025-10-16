"""
Flask API服务 - 2D路径规划接口
=====================================

提供RESTful API接口调用路径规划服务
接受JSON格式输入，返回最优避障航线
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import time
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any

# 导入路径规划模块
from path_planner_2d import PathPlanner2D, Point2D, Polygon2D

app = Flask(__name__)
CORS(app)  # 允许跨域访问


def validate_input(data: Dict) -> Tuple[bool, str]:
    """验证输入参数"""
    required_fields = ['start_point', 'end_point', 'aircraft']
    
    # 检查必需字段
    for field in required_fields:
        if field not in data:
            return False, f"缺少必需参数: {field}"
    
    # 验证起点终点格式
    start = data['start_point']
    end = data['end_point']
    
    if not isinstance(start, dict) or 'lat' not in start or 'lon' not in start:
        return False, "start_point格式错误，需要包含lat和lon字段"
    
    if not isinstance(end, dict) or 'lat' not in end or 'lon' not in end:
        return False, "end_point格式错误，需要包含lat和lon字段"
    
    # 验证飞行器参数
    aircraft = data['aircraft']
    if not isinstance(aircraft, dict) or 'speed' not in aircraft or 'max_range' not in aircraft:
        return False, "aircraft格式错误，需要包含speed和max_range字段"
    
    # 验证数值范围
    try:
        speed = float(aircraft['speed'])
        max_range = float(aircraft['max_range'])
        
        if speed <= 0:
            return False, "飞行器速度必须大于0"
        if max_range <= 0:
            return False, "飞行器续航里程必须大于0"
            
        # 验证网格密度
        if 'grid_density' in data:
            grid_density = float(data['grid_density'])
            if grid_density <= 0 or grid_density > 1:
                return False, "网格密度必须在0-1之间"
                
    except (ValueError, TypeError):
        return False, "数值参数格式错误"
    
    return True, ""


def parse_no_fly_zones(no_fly_zones: List) -> List[Polygon2D]:
    """解析禁飞区多边形"""
    polygons = []
    
    for zone in no_fly_zones:
        if not isinstance(zone, list) or len(zone) < 3:
            continue  # 跳过无效的多边形
        
        vertices = []
        for point in zone:
            if isinstance(point, dict) and 'lat' in point and 'lon' in point:
                # 经纬度格式
                vertices.append(Point2D(point['lon'], point['lat']))
            elif isinstance(point, list) and len(point) >= 2:
                # 数组格式 [lon, lat] 或 [x, y]
                vertices.append(Point2D(float(point[0]), float(point[1])))
            else:
                continue
        
        if len(vertices) >= 3:  # 至少3个点才能构成多边形
            polygons.append(Polygon2D(vertices))
    
    return polygons


def check_range_feasibility(path_distance: float, max_range: float) -> Dict[str, Any]:
    """检查航线是否在续航范围内"""
    if path_distance <= max_range:
        return {
            'feasible': True,
            'range_utilization': round(path_distance / max_range * 100, 1),
            'remaining_range': round(max_range - path_distance, 3)
        }
    else:
        return {
            'feasible': False,
            'range_deficit': round(path_distance - max_range, 3),
            'range_utilization': round(path_distance / max_range * 100, 1)
        }


def calculate_flight_time(distance: float, speed: float) -> Dict[str, float]:
    """计算飞行时间"""
    time_hours = distance / speed
    time_minutes = time_hours * 60
    
    return {
        'flight_time_hours': round(time_hours, 2),
        'flight_time_minutes': round(time_minutes, 1)
    }


def create_visualization_path(client_ip: str) -> str:
    """创建可视化文件保存路径"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # 精确到毫秒
    
    # 清理IP地址中的特殊字符
    clean_ip = client_ip.replace(":", "_").replace(".", "_")
    
    # 创建目录结构 /logger/{ip}/{timestamp}.html
    log_dir = f"logger/{clean_ip}"
    os.makedirs(log_dir, exist_ok=True)
    
    return f"{log_dir}/{timestamp}.html"


def plan_with_visualization(data: Dict) -> Tuple[Dict, str]:
    """执行路径规划并生成可视化文件"""
    # 解析参数
    start_point = Point2D(
        float(data['start_point']['lon']), 
        float(data['start_point']['lat'])
    )
    end_point = Point2D(
        float(data['end_point']['lon']), 
        float(data['end_point']['lat'])
    )
    
    aircraft_speed = float(data['aircraft']['speed'])
    aircraft_range = float(data['aircraft']['max_range'])
    grid_density = float(data.get('grid_density', 0.1))
    
    # 解析禁飞区
    no_fly_zones = []
    if 'no_fly_zones' in data and data['no_fly_zones']:
        no_fly_zones = parse_no_fly_zones(data['no_fly_zones'])
    
    # 生成可视化文件路径
    client_ip = request.remote_addr or "unknown"
    viz_path = create_visualization_path(client_ip)
    
    # 执行路径规划
    start_time = time.time()
    planner = PathPlanner2D(grid_resolution=grid_density)
    path, total_distance, fig = planner.plan_and_visualize(
        start_point, end_point, no_fly_zones, save_html=viz_path
    )
    planning_time = time.time() - start_time
    
    if not path:
        return None, viz_path
    
    # 计算指标
    direct_distance = start_point.distance_to(end_point)
    efficiency = (direct_distance / total_distance * 100) if total_distance > 0 else 0
    range_check = check_range_feasibility(total_distance, aircraft_range)
    flight_time = calculate_flight_time(total_distance, aircraft_speed)
    
    # 构建结果
    result = {
        'success': True,
        'path': {
            'waypoints': [{'lat': p.y, 'lon': p.x} for p in path],
            'total_waypoints': len(path)
        },
        'metrics': {
            'total_distance_km': round(total_distance, 3),
            'direct_distance_km': round(direct_distance, 3),
            'detour_distance_km': round(total_distance - direct_distance, 3),
            'efficiency_percent': round(efficiency, 1),
            'planning_time_seconds': round(planning_time, 3)
        },
        'flight_info': {
            **flight_time,
            'aircraft_speed_kmh': aircraft_speed
        },
        'range_check': range_check,
        'visualization': {
            'saved_to': viz_path,
            'client_ip': client_ip,
            'timestamp': datetime.now().isoformat()
        },
        'algorithm_info': {
            'grid_resolution': grid_density,
            'obstacles_count': len(no_fly_zones),
            'algorithm': 'A* Grid-based'
        }
    }
    
    return result, viz_path


@app.route('/path_planning', methods=['POST'])
def path_planning():
    """
    路径规划API接口
    
    请求格式:
    {
        "start_point": {"lat": 39.9042, "lon": 116.4074},
        "end_point": {"lat": 40.0583, "lon": 116.6014},
        "aircraft": {
            "speed": 100,          // km/h
            "max_range": 500       // km
        },
        "grid_density": 0.1,       // 可选，默认0.1
        "no_fly_zones": [          // 可选
            [
                {"lat": 39.95, "lon": 116.45},
                {"lat": 39.96, "lon": 116.46},
                {"lat": 39.97, "lon": 116.45}
            ]
        ]
    }
    
    返回格式:
    {
        "success": true,
        "path": [...],
        "metrics": {...},
        "range_check": {...}
    }
    """
    
    try:
        # 获取请求数据
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': '请求必须是JSON格式'
            }), 400
        
        data = request.get_json()
        
        # 验证输入
        is_valid, error_msg = validate_input(data)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': error_msg,
                'error_type': 'validation_error'
            }), 400
        
        # 解析参数
        start_point = Point2D(
            float(data['start_point']['lon']), 
            float(data['start_point']['lat'])
        )
        
        end_point = Point2D(
            float(data['end_point']['lon']), 
            float(data['end_point']['lat'])
        )
        
        aircraft_speed = float(data['aircraft']['speed'])
        aircraft_range = float(data['aircraft']['max_range'])
        
        grid_density = float(data.get('grid_density', 0.1))
        
        # 解析禁飞区
        no_fly_zones = []
        if 'no_fly_zones' in data and data['no_fly_zones']:
            no_fly_zones = parse_no_fly_zones(data['no_fly_zones'])
        
        # 执行路径规划并生成可视化
        print(f"🛩️ 开始路径规划: {start_point.x:.4f},{start_point.y:.4f} -> {end_point.x:.4f},{end_point.y:.4f}")
        print(f"📋 参数: 网格密度={grid_density}, 禁飞区={len(no_fly_zones)}个, 续航={aircraft_range}km")
        
        result, viz_path = plan_with_visualization(data)
        
        if not result:
            client_ip = request.remote_addr or "unknown"
            return jsonify({
                'success': False,
                'error': '未找到可行路径，请检查起点、终点和禁飞区设置',
                'visualization': {
                    'saved_to': viz_path,
                    'client_ip': client_ip,
                    'timestamp': datetime.now().isoformat()
                }
            }), 404
        
        print(f"✅ 路径规划完成: {result['path']['total_waypoints']}个航点, {result['metrics']['total_distance_km']}km")
        print(f"📊 可视化已保存到: {viz_path}")
        
        return jsonify(result)
        
    except Exception as e:
        error_trace = traceback.format_exc()
        print(f"❌ 路径规划错误: {str(e)}")
        print(f"错误详情:\n{error_trace}")
        
        return jsonify({
            'success': False,
            'error': f'服务器内部错误: {str(e)}',
            'error_type': type(e).__name__
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'service': '2D路径规划API',
        'version': '1.0.0',
        'timestamp': time.time()
    })


@app.route('/api_info', methods=['GET'])
def api_info():
    """API信息接口"""
    return jsonify({
        'service': '2D Flight Path Planning API',
        'version': '1.0.0',
        'endpoints': {
            'POST /path_planning': '路径规划主接口',
            'GET /health': '健康检查',
            'GET /api_info': 'API信息'
        },
        'features': [
            'A*网格路径规划算法',
            '多边形禁飞区避障',
            '飞行器续航检查', 
            '可调节精度网格',
            '飞行时间计算',
            '路径效率分析'
        ],
        'input_format': {
            'start_point': {'lat': 'number', 'lon': 'number'},
            'end_point': {'lat': 'number', 'lon': 'number'}, 
            'aircraft': {'speed': 'number (km/h)', 'max_range': 'number (km)'},
            'grid_density': 'number (0-1, optional, default: 0.1)',
            'no_fly_zones': 'array of polygon arrays (optional)'
        }
    })


if __name__ == '__main__':
    print("🚁 启动2D路径规划API服务")
    print("=" * 50)
    print("📡 服务地址: http://localhost:5000")
    print("🛠️ API接口:")
    print("   POST /path_planning - 路径规划")
    print("   GET  /health       - 健康检查") 
    print("   GET  /api_info     - API信息")
    print("=" * 50)
    
    # 开发模式运行
    app.run(host='0.0.0.0', port=5000, debug=True)