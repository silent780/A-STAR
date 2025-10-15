"""自定义异常类"""

class FlightPlanningError(Exception):
    """路径规划异常基类"""
    pass

class NoPathFoundError(FlightPlanningError):
    """找不到有效路径"""
    pass

class PathNotFoundError(FlightPlanningError):
    """路径未找到异常"""
    pass

class AircraftCapabilityError(FlightPlanningError):
    """飞行器能力不足"""
    pass

class InvalidInputError(FlightPlanningError):
    """输入参数无效"""
    pass
