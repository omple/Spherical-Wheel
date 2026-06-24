from math import atan2
import threading
import time
import dearpygui.dearpygui as dpg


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
        self.telemetry_x = 0.0
        self.telemetry_y = 0.0
        self.status = "Idle"
        self.last_camera_data = "None"
        self.lock = threading.Lock()

    def connect_callback(self):
        with self.lock:
            self.connected = True
            self.status = "Connected"

    def close_callback(self):
        with self.lock:
            self.gui_finished = True

    def robot_loop(self):
        try:
            while True:
                with self.lock:
                    if self.gui_finished:
                        break
                    connected = self.connected

                if connected:
                    x_pos, y_pos = self.controller.get_left_stick()

                    if x_pos is not None and y_pos is not None:
                        velocity = (x_pos**2 + y_pos**2) ** 0.5
                        angle = atan2(y_pos, x_pos)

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
                            self.status = "Receiving telemetry"

                    if self.camera_is_real and self.camera is not None:
                        if self.cap is None or not self.cap.isOpened():
                            self.cap = self.camera.start_camera()

                        frame = self.camera.read_frame(self.cap)
                        data = self.camera.process_frame(frame)

                        with self.lock:
                            self.last_camera_data = str(data) if data else "No camera data"

                time.sleep(0.01)
        finally:
            if self.cap is not None:
                self.cap.release()

    def update_gui(self):
        with self.lock:
            dpg.set_value("connected_text", f"Connected: {self.connected}")
            dpg.set_value(
                "telemetry_text",
                f"Telemetry: x={self.telemetry_x:.2f}, y={self.telemetry_y:.2f}"
            )
            dpg.set_value("status_text", f"Status: {self.status}")
            dpg.set_value("camera_text", f"Camera: {self.last_camera_data}")

    def run(self):
        dpg.create_context()

        with dpg.window(label="Robot Panel", width=700, height=400):
            dpg.add_text("Robot Control")
            dpg.add_text("Connected: False", tag="connected_text")
            dpg.add_text("Telemetry: x=0.00, y=0.00", tag="telemetry_text")
            dpg.add_text("Status: Idle", tag="status_text")
            dpg.add_text("Camera: None", tag="camera_text")
            dpg.add_button(label="Connect", callback=self.connect_callback)
            dpg.add_button(label="Close", callback=self.close_callback)

        dpg.create_viewport(title="Robot Panel", width=700, height=400)
        dpg.setup_dearpygui()
        dpg.show_viewport()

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