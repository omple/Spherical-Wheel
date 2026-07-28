import math
import re
from pathlib import Path
from typing import Optional, Tuple


def _find_config_header() -> Optional[Path]:
    """Locate config.h by walking upward from this module."""
    start = Path(__file__).resolve()
    for candidate in [start.parent, *start.parents]:
        path = candidate / "config.h"
        if path.exists():
            return path
    return None


def _read_wheel_diameter_mm_from_config() -> Optional[float]:
    """Read a wheel size from config.h if present."""
    header = _find_config_header()
    if header is None:
        return None

    text = header.read_text(encoding="utf-8", errors="ignore")
    patterns = [
        r"#define\s+WHEEL_DIAMETER_MM\s+([0-9.]+)",
        r"#define\s+WHEEL_DIAMETER\s+([0-9.]+)",
        r"#define\s+WHEEL_SIZE_MM\s+([0-9.]+)",
        r"#define\s+WHEEL_SIZE\s+([0-9.]+)",
        r"#define\s+WHEEL_RADIUS_MM\s+([0-9.]+)",
        r"#define\s+WHEEL_RADIUS\s+([0-9.]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = float(match.group(1))
            if "RADIUS" in pattern.upper():
                return value * 2.0
            return value
    return None


def _resolve_wheel_diameter_mm(wheel_diameter_mm: Optional[float] = None) -> float:
    if wheel_diameter_mm is not None:
        return float(wheel_diameter_mm)

    configured = _read_wheel_diameter_mm_from_config()
    if configured is not None:
        return configured

    return 40.0


def estimate_motor_rpms(
    linear_x_mps: float,
    linear_y_mps: float,
    angular_z_rad_s: float,
    wheel_diameter_mm: Optional[float] = None,
) -> Tuple[float, float, float]:
    """Estimate the three wheel motor RPMs from a desired motion vector.

    This mirrors the same inverse-kinematics structure used by the C++ wheel
    kinematics implementation: the three wheel motors are spaced 120° apart and
    the desired linear/rotational motion is mapped into each wheel's tangential
    speed. Wheel size is resolved from config.h when no explicit diameter is
    provided.
    """
    wheel_diameter_mm = _resolve_wheel_diameter_mm(wheel_diameter_mm)
    wheel_radius_m = (wheel_diameter_mm / 1000.0) / 2.0
    wheel_circumference_m = 2.0 * math.pi * wheel_radius_m

    # Three contact points separated by 120°; this is the standard inverse
    # kinematics mapping for a three-wheel spherical drive.
    wheel_1_speed_mps = (-math.sqrt(3.0) * linear_x_mps + linear_y_mps) / 2.0 + wheel_radius_m * angular_z_rad_s
    wheel_2_speed_mps = (math.sqrt(3.0) * linear_x_mps + linear_y_mps) / 2.0 + wheel_radius_m * angular_z_rad_s
    wheel_3_speed_mps = -linear_y_mps + wheel_radius_m * angular_z_rad_s

    m1_rpm = wheel_1_speed_mps / wheel_circumference_m * 60.0
    m2_rpm = wheel_2_speed_mps / wheel_circumference_m * 60.0
    m3_rpm = wheel_3_speed_mps / wheel_circumference_m * 60.0
    return m1_rpm, m2_rpm, m3_rpm


def estimate_m1_m2_m3_rpm(
    linear_x_mps: float,
    linear_y_mps: float,
    angular_z_rad_s: float,
    wheel_diameter_mm: Optional[float] = None,
) -> Tuple[float, float, float]:
    """Convenience wrapper that returns (m1_rpm, m2_rpm, m3_rpm)."""
    return estimate_motor_rpms(linear_x_mps, linear_y_mps, angular_z_rad_s, wheel_diameter_mm)
