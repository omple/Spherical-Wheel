import sys
from pathlib import Path
import toml

from data_output import DataOutput


SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

try:
    from mypkg.controller import Controller
    from mypkg.wifi_esp32 import WifiUDP
    from mypkg.camera import Camera
    from mypkg.frame.robot_frame import RobotFrame
except ImportError:
    from controller import Controller
    from wifi_esp32 import WifiUDP
    from camera import Camera
    from frame.robot_frame import RobotFrame


def load_config():
    config_path = Path(__file__).resolve().parents[1] / "config.toml"
    with open(config_path, "r") as f:
        return toml.load(f)


def connect_all(controller, wifi_esp32):
    if not controller.connect(timeout=8):
        print("Controller did not connect")
        controller = None
    else:
        print("Controller connected sucessfully")

    if not wifi_esp32.connect():
        print("WiFi ESP32 did not connect")
        raise TimeoutError("WiFi ESP32 did not connect")
    else:
        print("WiFi ESP32 connected sucessfully")


def main():
    config = load_config()

    controller = Controller(
        vendor_id=config["controller"]["vendor_id"],
        product_id=config["controller"]["product_id"],
    )

    wifi_esp32 = WifiUDP(
        ssid=config["wifi"]["ssid"],
        password=config["wifi"]["password"],
        in_port=config["wifi"]["udp_in_port"],
        out_port=config["wifi"]["udp_out_port"],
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

    data_output = DataOutput("data.csv")

    cap = None

    if robot_is_real:
        print("Real robot mode enabled. Establishing hardware connections.")
        connect_all(controller, wifi_esp32)
    else:
        print("No robot mode enabled. Skipping hardware connections.")

    if camera_is_real and camera is not None:
        print("Camera mode enabled. Initializing camera.")
        cap = camera.start_camera()

    robot_frame = RobotFrame(
        controller=controller,
        wifi_esp32=wifi_esp32,
        camera=camera,
        cap=cap,
        robot_is_real=robot_is_real,
        camera_is_real=camera_is_real,
        data_output=data_output
    )

    print("Starting display...")
    robot_frame.run()


if __name__ == "__main__":
    main()