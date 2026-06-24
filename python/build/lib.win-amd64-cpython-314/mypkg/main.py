from math import atan2
from pathlib import Path
import toml

from controller import Controller
from wifi_esp32 import WifiUDP
from camera import Camera
from UI import RobotDisplay


def load_config():
    config_path = Path(__file__).resolve().parents[1] / "config.toml"
    with open(config_path, "r") as f:
        return toml.load(f)


def connect_all(controller, wifi_esp32):
    if not controller.connect(timeout=8):
        raise TimeoutError("Controller did not connect")

    if not wifi_esp32.connect():
        raise TimeoutError("WiFi ESP32 did not connect")


def main():
    config = load_config()

    controller = Controller(
        vendor_id=config["controller"]["vendor_id"],
        product_id=config["controller"]["product_id"],
    )

    wifi_esp32 = WifiUDP(
        ssid=config["wifi"]["ssid"],
        password=config["wifi"]["password"],
        port=config["wifi"]["udp_port"],
    )


    robot_is_real = not config["robot"].get("no_robot", True)
    camera_is_real = config["robot"].get("has_camera", False)

    camera = (
        Camera(
            calibration_path=config["camera"].get("calib"),
            camera_index=config["camera"].get("camera"),
            tag_id=config["camera"].get("tag_id"),
            marker_cm=config["camera"].get("marker_cm"),
        )
        if camera_is_real
        else None
    )

    cap = None

    print("Starting Robot Control Panel...")

    if robot_is_real:
        print("Real robot mode enabled. Establishing hardware connections.")
        connect_all(controller, wifi_esp32)
    else:
        print("No robot mode enabled. Skipping hardware connections.")

    if camera_is_real and camera is not None:
        print("Camera mode enabled. Initializing camera.")
        cap = camera.start_camera()

    print("Starting display...")

    print("Entering main loop. Press Ctrl+C to exit.")

    try:
        while True:
            x_pos, y_pos = controller.get_left_stick()

            if x_pos is not None and y_pos is not None:
                print(f"Left Stick Position: x={x_pos:.2f}, y={y_pos:.2f}")

                velocity = (x_pos**2 + y_pos**2) ** 0.5
                angle = atan2(y_pos, x_pos)

                if robot_is_real:
                    wifi_esp32.send_data(velocity, angle)
                else:
                    print(f"Simulated Send to ESP32: velocity={velocity:.2f}, angle={angle:.2f}")

            if robot_is_real:
                x_ode, y_ode = wifi_esp32.receive_data()
            else:
                x_ode, y_ode = 0.0, 0.0

            if x_ode is not None and y_ode is not None:
                print(f"Received from ESP32: x={x_ode:.2f} cm, y={y_ode:.2f} cm")

            if camera_is_real and camera is not None:
                if cap is None or not cap.isOpened():
                    cap = camera.start_camera()
                    print("Camera re-initialized.")

                camera_frame = camera.read_frame(cap)
                data = camera.process_frame(camera_frame)

                if data:
                    print(f"Camera Data: {data}")
                else:
                    print("No camera data available.")

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        if cap is not None:
            cap.release()


if __name__ == "__main__":
    main()