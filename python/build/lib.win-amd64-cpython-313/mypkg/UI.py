import threading
import time
import dearpygui.dearpygui as dpg


class RobotDisplay:
    def __init__(self):
        self.gui_finished = False
        self.connected = False
        self.telemetry_x = 0.0
        self.telemetry_y = 0.0
        self.status = "Idle"
        self.lock = threading.Lock()

    def connect_callback(self):
        with self.lock:
            self.connected = True
            self.status = "Connected"

    def close_callback(self):
        with self.lock:
            self.gui_finished = True
        dpg.stop_dearpygui()

    def robot_loop(self):
        while True:
            with self.lock:
                if self.gui_finished:
                    break
                if self.connected:
                    self.telemetry_x += 0.1
                    self.telemetry_y += 0.2
                    self.status = "Receiving telemetry"

                    dpg.set_value("connected_text", f"Connected: {self.connected}")
                    dpg.set_value(
                        "telemetry_text",
                        f"Telemetry: x={self.telemetry_x:.2f}, y={self.telemetry_y:.2f}"
                    )
                    dpg.set_value("status_text", f"Status: {self.status}")

            time.sleep(0.01)

    def run(self):
        dpg.create_context()

        with dpg.window(label="Robot Panel", width=700, height=400):
            dpg.add_text("Robot Control")
            dpg.add_text(f"Connected: {self.connected}", tag="connected_text")
            dpg.add_text(
                f"Telemetry: x={self.telemetry_x:.2f}, y={self.telemetry_y:.2f}",
                tag="telemetry_text"
            )
            dpg.add_text(f"Status: {self.status}", tag="status_text")
            dpg.add_button(label="Connect", callback=lambda: self.connect_callback())
            dpg.add_button(label="Close", callback=lambda: self.close_callback())

        dpg.create_viewport(title="Robot Panel", width=700, height=400)
        dpg.setup_dearpygui()
        dpg.show_viewport()

        worker = threading.Thread(target=self.robot_loop, daemon=True)
        worker.start()

        dpg.start_dearpygui()

        with self.lock:
            self.gui_finished = True

        worker.join(timeout=1.0)
        dpg.destroy_context()


if __name__ == "__main__":
    app = RobotDisplay()
    app.run()