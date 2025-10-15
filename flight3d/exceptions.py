"""
Flight3D Exception Classes
==========================

Comprehensive exception handling for all flight planning operations.
"""

class FlightPlanningError(Exception):
    """Base exception for all flight planning related errors."""
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "FLIGHT_ERROR"
        self.details = details or {}
    
    def __str__(self):
        if self.details:
            return f"{self.message} (Code: {self.error_code}, Details: {self.details})"
        return f"{self.message} (Code: {self.error_code})"


class NoPathFoundError(FlightPlanningError):
    """Raised when no valid flight path can be found."""
    
    def __init__(self, message: str = "No valid flight path found", **kwargs):
        super().__init__(message, error_code="NO_PATH_FOUND", **kwargs)


class AircraftCapabilityError(FlightPlanningError):
    """Raised when aircraft capabilities are insufficient for the requested flight."""
    
    def __init__(self, message: str = "Aircraft capability insufficient", **kwargs):
        super().__init__(message, error_code="CAPABILITY_ERROR", **kwargs)


class InvalidInputError(FlightPlanningError):
    """Raised when input parameters are invalid."""
    
    def __init__(self, message: str = "Invalid input parameters", **kwargs):
        super().__init__(message, error_code="INVALID_INPUT", **kwargs)


class NoFlyZoneViolationError(FlightPlanningError):
    """Raised when flight path violates no-fly zone restrictions."""
    
    def __init__(self, message: str = "No-fly zone violation detected", **kwargs):
        super().__init__(message, error_code="NFZ_VIOLATION", **kwargs)


class AltitudeConstraintError(FlightPlanningError):
    """Raised when altitude constraints cannot be satisfied."""
    
    def __init__(self, message: str = "Altitude constraint violation", **kwargs):
        super().__init__(message, error_code="ALTITUDE_ERROR", **kwargs)


class DistanceConstraintError(FlightPlanningError):
    """Raised when distance exceeds aircraft range."""
    
    def __init__(self, message: str = "Distance exceeds aircraft range", **kwargs):
        super().__init__(message, error_code="DISTANCE_ERROR", **kwargs)


class ConfigurationError(FlightPlanningError):
    """Raised when system configuration is invalid."""
    
    def __init__(self, message: str = "Invalid configuration", **kwargs):
        super().__init__(message, error_code="CONFIG_ERROR", **kwargs)


class VisualizationError(FlightPlanningError):
    """Raised when visualization generation fails."""
    
    def __init__(self, message: str = "Visualization generation failed", **kwargs):
        super().__init__(message, error_code="VIZ_ERROR", **kwargs)


# Convenience mapping for error types
ERROR_TYPES = {
    "NO_PATH_FOUND": NoPathFoundError,
    "CAPABILITY_ERROR": AircraftCapabilityError,
    "INVALID_INPUT": InvalidInputError,
    "NFZ_VIOLATION": NoFlyZoneViolationError,
    "ALTITUDE_ERROR": AltitudeConstraintError,
    "DISTANCE_ERROR": DistanceConstraintError,
    "CONFIG_ERROR": ConfigurationError,
    "VIZ_ERROR": VisualizationError,
}

__all__ = [
    "FlightPlanningError",
    "NoPathFoundError",
    "AircraftCapabilityError", 
    "InvalidInputError",
    "NoFlyZoneViolationError",
    "AltitudeConstraintError",
    "DistanceConstraintError",
    "ConfigurationError",
    "VisualizationError",
    "ERROR_TYPES",
]
