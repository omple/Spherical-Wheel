from math import atan2
import threading
import time
import dearpygui.dearpygui as dpg
import re


class RobotDisplay:
    def __init__(self, controller, wifi_esp32, camera, cap, robot_is_real, camera_is_real):
        self.controller = controller
        self.wifi_esp32 = wifi_esp32
        self.camera = camera
        self.cap = cap
        self.robot_is_real = robot_is_real
        self.camera_is_real = camera_is_real

        self.gui_finished = False
        self.connected = False
        self.enabled = False

        self.telemetry_x = 0.0
        self.telemetry_y = 0.0
        self.camera_x_cm = 0.0
        self.camera_y_cm = 0.0
        self.controller_left_stick_x = 0.0
        self.controller_left_stick_y = 0.0
        self.status = "Idle"
        self.last_camera_data = "None"
        self.lock = threading.Lock()

        self.robot_data_source = "Real Hardware" if self.robot_is_real else "Simulated"
        self.camera_data_source = "Real Hardware" if self.camera_is_real else "Simulated"

        if self.robot_is_real and self.camera_is_real:
            self.system_data_source = "Robot: Real | Camera: Real"
        elif self.robot_is_real and not self.camera_is_real:
            self.system_data_source = "Robot: Real | Camera: Simulated"
        elif not self.robot_is_real and self.camera_is_real:
            self.system_data_source = "Robot: Simulated | Camera: Real"
        else:
            self.system_data_source = "Robot: Simulated | Camera: Simulated"

        self.telemetry_path_x = [self.telemetry_x]
        self.telemetry_path_y = [self.telemetry_y]

    def connect_callback(self):
        with self.lock:
            self.connected = True
            self.enabled = True
            self.status = "Connected and enabled"

    def disable_callback(self):
        with self.lock:
            self.enabled = False
            self.controller_left_stick_x = 0.0
            self.controller_left_stick_y = 0.0
            self.status = "Disabled"

    def quit_callback(self):
        with self.lock:
            self.enabled = False
            self.gui_finished = True
            self.status = "Quitting"
        dpg.stop_dearpygui()

    def robot_loop(self):
        try:
            while True:
                with self.lock:
                    if self.gui_finished:
                        break
                    connected = self.connected
                    enabled = self.enabled

                if connected and enabled:
                    if self.controller is not None:
                        self.controller_left_stick_x, self.controller_left_stick_y = self.controller.get_left_stick()
                    else:
                        self.controller_left_stick_x, self.controller_left_stick_y = 0.0, 0.0

                    if self.controller_left_stick_x is not None and self.controller_left_stick_y is not None:
                        velocity = (self.controller_left_stick_x**2 + self.controller_left_stick_y**2) ** 0.5
                        angle = atan2(self.controller_left_stick_y, self.controller_left_stick_x)

                        if self.robot_is_real:
                            self.wifi_esp32.send_data(velocity, angle)

                    if self.robot_is_real:
                        x_ode, y_ode = self.wifi_esp32.receive_data()
                    else:
                        x_ode, y_ode = 0.0, 0.0

                    with self.lock:
                        if x_ode is not None and y_ode is not None:
                            self.telemetry_x = x_ode
                            self.telemetry_y = y_ode
                            self.telemetry_path_x.append(x_ode)
                            self.telemetry_path_y.append(y_ode)

                            if len(self.telemetry_path_x) > 500:
                                self.telemetry_path_x.pop(0)
                                self.telemetry_path_y.pop(0)

                            self.status = "Receiving telemetry"

                    if self.camera_is_real and self.camera is not None:
                        if self.cap is None or not self.cap.isOpened():
                            self.cap = self.camera.start_camera()

                        frame = self.camera.read_frame(self.cap)
                        data = self.camera.process_frame(frame)

                        with self.lock:
                            self.last_camera_data = str(data) if data else "No camera data"
                            self.camera_x_cm = data['offset_cm'][0] if data else 0.0
                            self.camera_y_cm = data['offset_cm'][1] if data else 0.0

                elif connected and not enabled:
                    with self.lock:
                        self.status = "Connected but disabled"
                    self.controller_left_stick_x = 0.0
                    self.controller_left_stick_y = 0.0

                else:
                    with self.lock:
                        self.status = "Not connected"
                    self.controller_left_stick_x = 0.0
                    self.controller_left_stick_y = 0.0

                time.sleep(0.01)

        finally:
            if self.cap is not None:
                self.cap.release()

    def update_gui(self):
        with self.lock:
            connected = self.connected
            enabled = self.enabled
            telemetry_x = self.telemetry_x
            telemetry_y = self.telemetry_y
            telemetry_path_x = list(self.telemetry_path_x)
            telemetry_path_y = list(self.telemetry_path_y)
            status = self.status
            last_camera_data = self.last_camera_data
            camera_x_cm = self.camera_x_cm
            camera_y_cm = self.camera_y_cm
            left_x = self.controller_left_stick_x
            left_y = self.controller_left_stick_y
            controller_present = self.controller is not None

        dpg.set_value("connected_text", f"Connected: {connected}")
        dpg.set_value("enabled_text", f"Enabled: {enabled}")
        dpg.set_value("telemetry_text", f"Telemetry: x={telemetry_x:.2f} cm, y={telemetry_y:.2f} cm")
        dpg.set_value("status_text", f"Status: {status}")
        dpg.set_value("camera_text", f"Camera: {last_camera_data}")
        dpg.set_value("camera_pos_text", f"Camera X: {camera_x_cm:.2f} cm, Camera Y: {camera_y_cm:.2f} cm")

        dpg.set_value("telemetry_point_series", [[telemetry_x], [telemetry_y]])
        dpg.set_value("telemetry_trail_series", [telemetry_path_x, telemetry_path_y])

        dpg.set_value("pos_series", [[camera_x_cm], [camera_y_cm]])
        dpg.set_value("left_stick_line", [[0.0, left_x], [0.0, left_y]])
        dpg.set_value("controller_status_text", f"Controller: {'Connected' if controller_present else 'Not connected'}")
        dpg.set_value("left_stick_text", f"Left Stick: x={left_x:.2f}, y={left_y:.2f}")
        dpg.set_value("system_source_text", f"System Source: {self.system_data_source}")
        dpg.set_value("robot_source_text", f"Robot Source: {self.robot_data_source}")
        dpg.set_value("camera_source_text", f"Camera Source: {self.camera_data_source}")

        dpg.configure_item("start_button", enabled=not enabled)
        dpg.configure_item("disable_button", enabled=enabled)

    def run(self):
        dpg.create_context()

        with dpg.window(label="System Controls", pos=(20, 40), width=300, height=250):
            dpg.add_text("Connected: False", tag="connected_text")
            dpg.add_text("Enabled: False", tag="enabled_text")
            dpg.add_text(f"System Source: {self.system_data_source}", tag="system_source_text")
            dpg.add_text(f"Robot Source: {self.robot_data_source}", tag="robot_source_text")
            dpg.add_text(f"Camera Source: {self.camera_data_source}", tag="camera_source_text")

            dpg.add_button(label="Start", tag="start_button", callback=self.connect_callback)
            dpg.add_button(label="Disable", tag="disable_button", callback=self.disable_callback)
            dpg.add_button(label="Quit", tag="quit_button", callback=self.quit_callback)

        with dpg.window(label="Telemetry", pos=(20, 320), width=300, height=360):
            dpg.add_text("Telemetry: x=0.00 cm, y=0.00 cm", tag="telemetry_text")
            dpg.add_text("Status: Idle", tag="status_text")
            dpg.add_text("Camera X: 0.00 cm, Camera Y: 0.00 cm", tag="camera_pos_text")

            with dpg.plot(label="Telemetry Position (cm)", height=220, width=280):
                dpg.add_plot_legend()
                dpg.add_plot_axis(dpg.mvXAxis, label="X (cm)", tag="telemetry_x_axis")
                dpg.add_plot_axis(dpg.mvYAxis, label="Y (cm)", tag="telemetry_y_axis")

                dpg.add_line_series(
                    self.telemetry_path_x,
                    self.telemetry_path_y,
                    label="Path",
                    parent="telemetry_y_axis",
                    tag="telemetry_trail_series"
                )

                dpg.add_scatter_series(
                    [self.telemetry_x],
                    [self.telemetry_y],
                    label="Current Position",
                    parent="telemetry_y_axis",
                    tag="telemetry_point_series"
                )

        with dpg.window(label="Camera", pos=(340, 40), width=420, height=450):
            dpg.add_text("Camera feed area")
            dpg.add_text("Camera: None", tag="camera_text")
            with dpg.plot(label="Position on XY Plane", height=340, width=400):
                dpg.add_plot_legend()
                dpg.add_plot_axis(dpg.mvXAxis, label="X Position", tag="x_axis")
                dpg.add_plot_axis(dpg.mvYAxis, label="Y Position", tag="y_axis")
                dpg.add_scatter_series(
                    [self.camera_x_cm], [self.camera_y_cm],
                    label="Robot Position",
                    parent="y_axis",
                    tag="pos_series"
                )

        with dpg.window(label="Controller", pos=(780, 40), width=300, height=380):
            dpg.add_text("Controller status")
            dpg.add_text("Controller: Not connected", tag="controller_status_text")
            dpg.add_text("Left Stick: x=0.00, y=0.00", tag="left_stick_text")
            with dpg.plot(label="Left Stick Position", height=250, width=250):
                dpg.add_plot_legend()
                dpg.add_plot_axis(dpg.mvXAxis, label="X Axis", tag="left_stick_x_axis")
                dpg.add_plot_axis(dpg.mvYAxis, label="Y Axis", tag="left_stick_y_axis")
                dpg.add_line_series(
                    [0.0, self.controller_left_stick_x], [0.0, self.controller_left_stick_y],
                    label="Stick Vector",
                    parent="left_stick_y_axis",
                    tag="left_stick_line"
                )

        with dpg.window(label="Logs", pos=(340, 510), width=740, height=180):
            dpg.add_text("System log")

        dpg.create_viewport(title="Dashboard", width=1200, height=800)
        dpg.setup_dearpygui()
        dpg.show_viewport()

        dpg.set_axis_limits("x_axis", -50, 50)
        dpg.set_axis_limits("y_axis", -50, 50)
        dpg.set_axis_limits("left_stick_x_axis", -1, 1)
        dpg.set_axis_limits("left_stick_y_axis", -1, 1)
        dpg.set_axis_limits("telemetry_x_axis", -100, 100)
        dpg.set_axis_limits("telemetry_y_axis", -100, 100)

        worker = threading.Thread(target=self.robot_loop, daemon=True)
        worker.start()

        while dpg.is_dearpygui_running():
            with self.lock:
                if self.gui_finished:
                    break
            self.update_gui()
            dpg.render_dearpygui_frame()

        with self.lock:
            self.gui_finished = True

        worker.join(timeout=1.0)
        dpg.destroy_context()