"""
Flight3D Core Models
===================

High-performance data models for aircraft, coordinates, no-fly zones, and flight maps.
Optimized for speed and memory efficiency with comprehensive validation.
"""

import json
import numpy as np
from typing import List, Tuple, Dict, Any, Union, Optional
from dataclasses import dataclass, field
from pathlib import Path
import logging

from ..exceptions import InvalidInputError, ConfigurationError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Coordinate:
    """
    Immutable geographic coordinate with altitude.
    
    Attributes:
        lat (float): Latitude in decimal degrees (-90 to 90)
        lon (float): Longitude in decimal degrees (-180 to 180) 
        alt (float): Altitude in meters above sea level
    
    Example:
        >>> coord = Coordinate(39.9042, 116.4074, 500)
        >>> print(f"Beijing: {coord}")
        Beijing: Coordinate(lat=39.9042, lon=116.4074, alt=500.0)
    """
    
    lat: float
    lon: float
    alt: float
    
    def __post_init__(self):
        """Validate coordinate values."""
        if not -90 <= self.lat <= 90:
            raise InvalidInputError(f"Latitude must be between -90 and 90, got {self.lat}")
        if not -180 <= self.lon <= 180:
            raise InvalidInputError(f"Longitude must be between -180 and 180, got {self.lon}")
        if self.alt < -500:  # Allow some below-sea-level coordinates
            raise InvalidInputError(f"Altitude must be >= -500m, got {self.alt}")
    
    def to_tuple(self) -> Tuple[float, float, float]:
        """Convert to tuple format."""
        return (self.lat, self.lon, self.alt)
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary format."""
        return {"lat": self.lat, "lon": self.lon, "alt": self.alt}
    
    def distance_to(self, other: 'Coordinate') -> float:
        """
        Calculate 3D distance to another coordinate in meters.
        
        Uses geodesic distance for ground projection and Euclidean for altitude.
        
        Args:
            other: Target coordinate
            
        Returns:
            Distance in meters
        """
        try:
            from geopy.distance import geodesic
            ground_dist = geodesic((self.lat, self.lon), (other.lat, other.lon)).meters
            alt_diff = abs(self.alt - other.alt)
            return np.sqrt(ground_dist**2 + alt_diff**2)
        except ImportError:
            # Fallback to haversine approximation
            return self._haversine_distance(other)
    
    def _haversine_distance(self, other: 'Coordinate') -> float:
        """Haversine distance calculation fallback."""
        R = 6371000  # Earth radius in meters
        
        lat1, lon1 = np.radians(self.lat), np.radians(self.lon)
        lat2, lon2 = np.radians(other.lat), np.radians(other.lon)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = (np.sin(dlat/2)**2 + 
             np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2)
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
        
        ground_dist = R * c
        alt_diff = abs(self.alt - other.alt)
        
        return np.sqrt(ground_dist**2 + alt_diff**2)
    
    @classmethod
    def from_tuple(cls, coord_tuple: Tuple[float, float, float]) -> 'Coordinate':
        """Create coordinate from tuple."""
        return cls(*coord_tuple)
    
    @classmethod
    def from_dict(cls, coord_dict: Dict[str, float]) -> 'Coordinate':
        """Create coordinate from dictionary."""
        return cls(coord_dict['lat'], coord_dict['lon'], coord_dict['alt'])


class Aircraft:
    """
    Advanced aircraft configuration with performance modeling.
    
    Supports both simple parameter configuration and complex performance profiles.
    """
    
    def __init__(self, 
                 speed: float = 50.0,
                 max_range: float = 100000.0,
                 max_altitude: float = 1000.0,
                 min_altitude: float = 50.0,
                 climb_rate: float = 5.0,
                 descent_rate: float = 5.0,
                 turn_radius: float = 100.0,
                 fuel_consumption: float = 10.0,
                 name: str = "Default Aircraft",
                 **kwargs):
        """
        Initialize aircraft with performance parameters.
        
        Args:
            speed: Cruising speed in m/s
            max_range: Maximum range in meters
            max_altitude: Maximum altitude in meters
            min_altitude: Minimum safe altitude in meters
            climb_rate: Maximum climb rate in m/s
            descent_rate: Maximum descent rate in m/s  
            turn_radius: Minimum turn radius in meters
            fuel_consumption: Fuel consumption in L/hour
            name: Aircraft identifier
            **kwargs: Additional custom parameters
        """
        self.speed = float(speed)
        self.max_range = float(max_range)
        self.max_altitude = float(max_altitude)
        self.min_altitude = float(min_altitude)
        self.climb_rate = float(climb_rate)
        self.descent_rate = float(descent_rate)
        self.turn_radius = float(turn_radius)
        self.fuel_consumption = float(fuel_consumption)
        self.name = str(name)
        self.custom_params = kwargs
        
        self._validate_parameters()
        logger.info(f"Aircraft '{self.name}' configured successfully")
    
    def _validate_parameters(self):
        """Validate all aircraft parameters."""
        validations = [
            (self.speed > 0, f"Speed must be positive, got {self.speed}"),
            (self.max_range > 0, f"Max range must be positive, got {self.max_range}"),
            (self.max_altitude > self.min_altitude, 
             f"Max altitude ({self.max_altitude}) must be > min altitude ({self.min_altitude})"),
            (self.min_altitude >= 0, f"Min altitude must be non-negative, got {self.min_altitude}"),
            (self.climb_rate > 0, f"Climb rate must be positive, got {self.climb_rate}"),
            (self.descent_rate > 0, f"Descent rate must be positive, got {self.descent_rate}"),
            (self.turn_radius > 0, f"Turn radius must be positive, got {self.turn_radius}"),
            (self.fuel_consumption >= 0, f"Fuel consumption must be non-negative, got {self.fuel_consumption}")
        ]
        
        for condition, message in validations:
            if not condition:
                raise InvalidInputError(message)
    
    def can_reach(self, start: Coordinate, end: Coordinate) -> bool:
        """Check if aircraft can reach destination."""
        distance = start.distance_to(end)
        altitude_ok = (start.alt <= self.max_altitude and 
                      end.alt <= self.max_altitude and
                      start.alt >= self.min_altitude and
                      end.alt >= self.min_altitude)
        return distance <= self.max_range and altitude_ok
    
    def estimated_flight_time(self, distance: float) -> float:
        """Estimate flight time in seconds for given distance."""
        return distance / self.speed
    
    def to_dict(self) -> Dict[str, Any]:
        """Export aircraft configuration to dictionary."""
        return {
            "speed": self.speed,
            "max_range": self.max_range, 
            "max_altitude": self.max_altitude,
            "min_altitude": self.min_altitude,
            "climb_rate": self.climb_rate,
            "descent_rate": self.descent_rate,
            "turn_radius": self.turn_radius,
            "fuel_consumption": self.fuel_consumption,
            "name": self.name,
            **self.custom_params
        }
    
    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> 'Aircraft':
        """Create aircraft from dictionary configuration."""
        return cls(**config)
    
    @classmethod
    def from_json_file(cls, file_path: Union[str, Path]) -> 'Aircraft':
        """Load aircraft configuration from JSON file."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise ConfigurationError(f"Aircraft config file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return cls.from_dict(config)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in aircraft config: {e}")
        except Exception as e:
            raise ConfigurationError(f"Error loading aircraft config: {e}")
    
    def save_to_json(self, file_path: Union[str, Path]):
        """Save aircraft configuration to JSON file."""
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
        
        logger.info(f"Aircraft config saved to {file_path}")


class NoFlyZone:
    """
    Advanced no-fly zone with complex 3D geometry support.
    
    Supports both simple bounding box and complex polyhedral definitions.
    """
    
    def __init__(self, 
                 vertices: List[Coordinate],
                 name: str = "No-Fly Zone",
                 zone_type: str = "restricted",
                 priority: int = 1,
                 time_restrictions: Optional[Dict] = None):
        """
        Initialize no-fly zone.
        
        Args:
            vertices: List of coordinates defining the zone boundary
            name: Zone identifier
            zone_type: Type of restriction (restricted, dangerous, prohibited)
            priority: Priority level (1=highest, 10=lowest)
            time_restrictions: Optional time-based restrictions
        """
        if len(vertices) < 3:
            raise InvalidInputError("No-fly zone requires at least 3 vertices")
        
        self.vertices = list(vertices)
        self.name = str(name)
        self.zone_type = str(zone_type)
        self.priority = int(priority)
        self.time_restrictions = time_restrictions or {}
        
        self._build_bounds()
        self._validate_geometry()
        
        logger.info(f"No-fly zone '{self.name}' created with {len(vertices)} vertices")
    
    def _build_bounds(self):
        """Build axis-aligned bounding box for efficient collision detection."""
        lats = [v.lat for v in self.vertices]
        lons = [v.lon for v in self.vertices]  
        alts = [v.alt for v in self.vertices]
        
        self.min_lat, self.max_lat = min(lats), max(lats)
        self.min_lon, self.max_lon = min(lons), max(lons)
        self.min_alt, self.max_alt = min(alts), max(alts)
        
        # Calculate volume and center
        self.volume = ((self.max_lat - self.min_lat) * 111000 *
                      (self.max_lon - self.min_lon) * 111000 * 
                      (self.max_alt - self.min_alt))
        
        self.center = Coordinate(
            (self.min_lat + self.max_lat) / 2,
            (self.min_lon + self.max_lon) / 2,
            (self.min_alt + self.max_alt) / 2
        )
    
    def _validate_geometry(self):
        """Validate zone geometry."""
        if self.min_lat >= self.max_lat or self.min_lon >= self.max_lon:
            raise InvalidInputError("Invalid no-fly zone geometry: degenerate bounds")
        
        if self.volume <= 0:
            raise InvalidInputError("No-fly zone must have positive volume")
    
    def contains(self, coord: Coordinate, margin: float = 0) -> bool:
        """
        Check if coordinate is inside the no-fly zone.
        
        Args:
            coord: Coordinate to test
            margin: Safety margin in meters
            
        Returns:
            True if coordinate is inside (or within margin)
        """
        # Fast bounding box check first
        if not self._in_bounds(coord, margin):
            return False
        
        # For simple rectangular zones, bounding box is sufficient
        if len(self.vertices) == 4:
            return True
        
        # For complex polygons, use point-in-polygon algorithm
        return self._point_in_polygon_3d(coord, margin)
    
    def _in_bounds(self, coord: Coordinate, margin: float = 0) -> bool:
        """Check if coordinate is within bounding box plus margin."""
        margin_deg = margin / 111000  # Convert meters to degrees (approximate)
        margin_alt = margin
        
        return (self.min_lat - margin_deg <= coord.lat <= self.max_lat + margin_deg and
                self.min_lon - margin_deg <= coord.lon <= self.max_lon + margin_deg and  
                self.min_alt - margin_alt <= coord.alt <= self.max_alt + margin_alt)
    
    def _point_in_polygon_3d(self, coord: Coordinate, margin: float = 0) -> bool:
        """3D point-in-polygon test (simplified for rectangular zones)."""
        # For now, use bounding box method
        # TODO: Implement full 3D polygon containment for complex shapes
        return self._in_bounds(coord, margin)
    
    def distance_to(self, coord: Coordinate) -> float:
        """Calculate minimum distance from coordinate to zone boundary."""
        if self.contains(coord):
            return 0.0
        
        # Calculate distance to bounding box
        lat_dist = max(0, max(self.min_lat - coord.lat, coord.lat - self.max_lat)) * 111000
        lon_dist = max(0, max(self.min_lon - coord.lon, coord.lon - self.max_lon)) * 111000  
        alt_dist = max(0, max(self.min_alt - coord.alt, coord.alt - self.max_alt))
        
        return np.sqrt(lat_dist**2 + lon_dist**2 + alt_dist**2)
    
    def get_bounds(self) -> Tuple[float, float, float, float, float, float]:
        """Get zone bounds as tuple."""
        return (self.min_lat, self.max_lat, self.min_lon, 
                self.max_lon, self.min_alt, self.max_alt)
    
    def to_dict(self) -> Dict[str, Any]:
        """Export zone to dictionary."""
        return {
            "name": self.name,
            "zone_type": self.zone_type,
            "priority": self.priority,
            "vertices": [v.to_dict() for v in self.vertices],
            "time_restrictions": self.time_restrictions,
            "bounds": self.get_bounds(),
            "volume": self.volume
        }


class FlightMap:
    """
    Advanced flight map with spatial indexing and collision detection.
    
    Provides efficient spatial queries and path validation for large numbers
    of no-fly zones and complex airspace constraints.
    """
    
    def __init__(self, 
                 bounds: Tuple[float, float, float, float, float, float],
                 no_fly_zones: Optional[List[NoFlyZone]] = None,
                 name: str = "Flight Map",
                 coordinate_system: str = "WGS84"):
        """
        Initialize flight map.
        
        Args:
            bounds: Map boundaries (min_lat, max_lat, min_lon, max_lon, min_alt, max_alt)
            no_fly_zones: List of no-fly zones
            name: Map identifier  
            coordinate_system: Coordinate reference system
        """
        self.min_lat, self.max_lat = bounds[0], bounds[1]
        self.min_lon, self.max_lon = bounds[2], bounds[3] 
        self.min_alt, self.max_alt = bounds[4], bounds[5]
        self.name = str(name)
        self.coordinate_system = str(coordinate_system)
        
        self.no_fly_zones = list(no_fly_zones or [])
        
        self._validate_bounds()
        self._build_spatial_index()
        
        logger.info(f"Flight map '{self.name}' initialized with {len(self.no_fly_zones)} no-fly zones")
    
    def _validate_bounds(self):
        """Validate map boundaries."""
        if self.min_lat >= self.max_lat or self.min_lon >= self.max_lon:
            raise InvalidInputError("Invalid map bounds: latitude/longitude")
        if self.min_alt >= self.max_alt:
            raise InvalidInputError("Invalid map bounds: altitude")
        if not (-90 <= self.min_lat <= 90 and -90 <= self.max_lat <= 90):
            raise InvalidInputError("Latitude bounds must be within [-90, 90]")
        if not (-180 <= self.min_lon <= 180 and -180 <= self.max_lon <= 180):
            raise InvalidInputError("Longitude bounds must be within [-180, 180]")
    
    def _build_spatial_index(self):
        """Build spatial index for efficient collision detection."""
        # Simple grid-based spatial index
        self.grid_size = 0.01  # 0.01 degree grid cells
        self.zone_grid = {}
        
        for zone in self.no_fly_zones:
            # Add zone to all grid cells it overlaps
            min_grid_lat = int(zone.min_lat / self.grid_size)
            max_grid_lat = int(zone.max_lat / self.grid_size) + 1
            min_grid_lon = int(zone.min_lon / self.grid_size)
            max_grid_lon = int(zone.max_lon / self.grid_size) + 1
            
            for lat_idx in range(min_grid_lat, max_grid_lat):
                for lon_idx in range(min_grid_lon, max_grid_lon):
                    grid_key = (lat_idx, lon_idx)
                    if grid_key not in self.zone_grid:
                        self.zone_grid[grid_key] = []
                    self.zone_grid[grid_key].append(zone)
    
    def add_no_fly_zone(self, zone: NoFlyZone):
        """Add a no-fly zone to the map."""
        self.no_fly_zones.append(zone)
        self._build_spatial_index()  # Rebuild index
        logger.info(f"Added no-fly zone '{zone.name}' to map")
    
    def remove_no_fly_zone(self, zone_name: str) -> bool:
        """Remove a no-fly zone by name."""
        initial_count = len(self.no_fly_zones)
        self.no_fly_zones = [z for z in self.no_fly_zones if z.name != zone_name]
        
        if len(self.no_fly_zones) < initial_count:
            self._build_spatial_index()
            logger.info(f"Removed no-fly zone '{zone_name}' from map")
            return True
        return False
    
    def is_valid_coordinate(self, coord: Coordinate, safety_margin: float = 0) -> bool:
        """
        Check if coordinate is valid (within bounds and not in no-fly zones).
        
        Args:
            coord: Coordinate to validate
            safety_margin: Safety margin in meters
            
        Returns:
            True if coordinate is valid
        """
        # Check map bounds
        if not (self.min_lat <= coord.lat <= self.max_lat and
                self.min_lon <= coord.lon <= self.max_lon and
                self.min_alt <= coord.alt <= self.max_alt):
            return False
        
        # Fast spatial index lookup
        grid_lat = int(coord.lat / self.grid_size)
        grid_lon = int(coord.lon / self.grid_size)
        grid_key = (grid_lat, grid_lon)
        
        zones_to_check = self.zone_grid.get(grid_key, [])
        
        # Check collision with no-fly zones
        return not any(zone.contains(coord, safety_margin) for zone in zones_to_check)
    
    def get_nearby_zones(self, coord: Coordinate, radius: float = 1000) -> List[NoFlyZone]:
        """Get no-fly zones within radius of coordinate."""
        nearby_zones = []
        
        for zone in self.no_fly_zones:
            if zone.distance_to(coord) <= radius:
                nearby_zones.append(zone)
        
        return sorted(nearby_zones, key=lambda z: z.distance_to(coord))
    
    def get_bounds(self) -> Tuple[float, float, float, float, float, float]:
        """Get map bounds as tuple."""
        return (self.min_lat, self.max_lat, self.min_lon,
                self.max_lon, self.min_alt, self.max_alt)
    
    def get_area_km2(self) -> float:
        """Calculate map area in square kilometers."""
        lat_diff = self.max_lat - self.min_lat
        lon_diff = self.max_lon - self.min_lon
        return lat_diff * lon_diff * 111.32 * 111.32  # Approximate
    
    def to_dict(self) -> Dict[str, Any]:
        """Export map to dictionary."""
        return {
            "name": self.name,
            "coordinate_system": self.coordinate_system,
            "bounds": self.get_bounds(),
            "area_km2": self.get_area_km2(),
            "no_fly_zones": [zone.to_dict() for zone in self.no_fly_zones]
        }


__all__ = [
    "Coordinate",
    "Aircraft", 
    "NoFlyZone",
    "FlightMap"
]
