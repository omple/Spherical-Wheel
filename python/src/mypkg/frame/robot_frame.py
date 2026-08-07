import threading
import time
import dearpygui.dearpygui as dpg

try:
    from .robot_loop import robot_loop
    from .state import RobotState
except ImportError:
    from robot_loop import robot_loop
    from state import RobotState
from .windows import (
    build_camera_window,
    build_controller_window,
    build_logs_window,
    build_system_controls_window,
    build_telemetry_window,
    initialize_camera_window,
    initialize_controller_window,
    initialize_logs_window,
    initialize_system_controls_window,
    initialize_telemetry_window,
    configure_camera_window_axes,
    configure_controller_window_axes,
    configure_telemetry_window_axes,
    update_camera_window,
    update_controller_window,
    update_system_controls_window,
    update_telemetry_window,
)


class RobotFrame:
    def __init__(self, controller, wifi_esp32, camera, cap, robot_is_real, camera_is_real, data_output):
        self.controller = controller
        self.wifi_esp32 = wifi_esp32
        self.camera = camera
        self.cap = cap
        self.robot_is_real = robot_is_real
        self.camera_is_real = camera_is_real
        self.data_output = data_output

        self.gui_finished = False
        self.lock = threading.Lock()
        self.state = RobotState()
        self.state.configure_sources(self.robot_is_real, self.camera_is_real)

    def connect_callback(self):
        with self.lock:
            self.state.connected = True
            self.state.enabled = True
            self.state.status = "Connected and enabled"

    def disable_callback(self):
        with self.lock:
            self.state.enabled = False
            self.state.controller_left_stick_x = 0.0
            self.state.controller_left_stick_y = 0.0
            self.state.status = "Disabled"

    def zero_callback(self):
        with self.lock:
            self.state.telemetry_zero_offset_x = self.state.telemetry_raw_x
            self.state.telemetry_zero_offset_y = self.state.telemetry_raw_y
            self.state.telemetry_x = 0.0
            self.state.telemetry_y = 0.0
            self.state.telemetry_time_stamp = 0.0
            self.state.telemetry_path_x = [0.0]
            self.state.telemetry_path_y = [0.0]
            self.state.status = "Client zero set"

    def quit_callback(self):
        with self.lock:
            self.state.enabled = False
            self.gui_finished = True
            self.state.status = "Quitting"
        dpg.stop_dearpygui()

    def update_gui(self):
        update_system_controls_window(self)
        update_telemetry_window(self)
        update_camera_window(self)
        update_controller_window(self)
        

    def run(self):
        dpg.create_context()

        initialize_system_controls_window(self)
        initialize_telemetry_window(self)
        initialize_camera_window(self)
        initialize_controller_window(self)
        initialize_logs_window(self)

        build_system_controls_window(self)
        build_telemetry_window(self)
        build_camera_window(self)
        build_controller_window(self)
        build_logs_window(self)

        dpg.create_viewport(title="Dashboard", width=1200, height=800)
        dpg.setup_dearpygui()
        dpg.show_viewport()

        configure_camera_window_axes()
        configure_controller_window_axes()
        configure_telemetry_window_axes()

        worker = threading.Thread(target=robot_loop, args=(self,), daemon=True)
        worker.start()

        target_frame_seconds = 1.0 / 30.0

        while dpg.is_dearpygui_running():
            frame_start = time.perf_counter()

            with self.lock:
                if self.gui_finished:
                    break

            self.update_gui()
            dpg.render_dearpygui_frame()

            frame_time = time.perf_counter() - frame_start
            if frame_time < target_frame_seconds:
                time.sleep(target_frame_seconds - frame_time)

        with self.lock:
            self.gui_finished = True

        worker.join(timeout=1.0)
        dpg.destroy_context()