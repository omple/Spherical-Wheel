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
        r"#define\s+WHEEL_RADIUS\s+([0-9.]+[f]?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = float(match.group(1).rstrip('f'))
            if "RADIUS" in pattern.upper():
                return value * 2.0 * 1000.0 if "RADIUS_MM" not in pattern.upper() else value * 2.0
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
    linear_x_percent: float,
    linear_y_percent: float,
    angular_z_percent: float = 0.0,
    max_motor_rpm: float = 29.0,
) -> Tuple[float, float, float]:
    """Estimate the three wheel motor RPMs from normalized joystick inputs.

    The inputs are expected to be normalized values in the range [-1.0, 1.0].
    The returned wheel RPMs are scaled so the largest magnitude does not exceed
    max_motor_rpm.
    """
    # Three contact points separated by 120°; this is the standard inverse
    # kinematics mapping for a three-wheel spherical drive.
    wheel_1_rpm = (-math.sqrt(3.0) * linear_x_percent + linear_y_percent) / 2.0 + angular_z_percent
    wheel_2_rpm = (math.sqrt(3.0) * linear_x_percent + linear_y_percent) / 2.0 + angular_z_percent
    wheel_3_rpm = -linear_y_percent + angular_z_percent

    max_raw_rpm = max(abs(wheel_1_rpm), abs(wheel_2_rpm), abs(wheel_3_rpm))
    if max_raw_rpm > 0.0:
        scale = max_motor_rpm / max_raw_rpm
    else:
        scale = 0.0

    m1_rpm = wheel_1_rpm * scale
    m2_rpm = wheel_2_rpm * scale
    m3_rpm = wheel_3_rpm * scale
    return m1_rpm, m2_rpm, m3_rpm


def estimate_m1_m2_m3_rpm(
    linear_x_percent: float,
    linear_y_percent: float,
    angular_z_percent: float = 0.0,
    max_motor_rpm: float = 29.0,
) -> Tuple[float, float, float]:
    """Convenience wrapper that returns (m1_rpm, m2_rpm, m3_rpm)."""
    return estimate_motor_rpms(linear_x_percent, linear_y_percent, angular_z_percent, max_motor_rpm)
