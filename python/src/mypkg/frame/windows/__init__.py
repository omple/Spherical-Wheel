"""Window helpers for the UI frame."""

from .camera import (
    build_camera_window,
    configure_camera_window_axes,
    initialize_camera_window,
    update_camera_window,
)
from .controller import (
    build_controller_window,
    configure_controller_window_axes,
    initialize_controller_window,
    update_controller_window,
)
from .logs import build_logs_window, initialize_logs_window, update_logs_window
from .system_controls import (
    build_system_controls_window,
    initialize_system_controls_window,
    update_system_controls_window,
)
from .telemetry import (
    build_telemetry_window,
    configure_telemetry_window_axes,
    initialize_telemetry_window,
    update_telemetry_window,
)
