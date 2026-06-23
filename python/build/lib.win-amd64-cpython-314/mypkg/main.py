from math import atan2

import toml
from controller import Controller
from wifi_esp32 import WifiUDP
from UI import RobotUI

with open('python\\src\\config.toml', 'r') as f:
    config = toml.load(f)

controller = Controller(vendor_id=config['controller']['vendor_id'], product_id=config['controller']['product_id'])
wifi_esp32 = WifiUDP(ssid=config['wifi']['ssid'], password=config['wifi']['password'], port=config['wifi']['udp_port'])
robot_ui = RobotUI()

def connect_all(controller, wifi_esp32):
    if not controller.connect(timeout=8):
        raise TimeoutError("Controller did not connect")

    if not wifi_esp32.connect():
        raise TimeoutError("WiFi ESP32 did not connect")

    return True

def main():
    connect_all(controller, wifi_esp32)
    
    while True:
        xPos, yPos = controller.get_left_stick()
        print(f"Left Stick Position: x={xPos:.2f}, y={yPos:.2f}")
        if xPos is not None and yPos is not None:
            velocity = (xPos**2 + yPos**2)**0.5
            angle = atan2(yPos, xPos)
            wifi_esp32.send_data(velocity, angle)
        x_ode, y_ode = wifi_esp32.receive_data()
        if x_ode is not None and y_ode is not None:
            print(f"Received from ESP32: x={x_ode:.2f} cm, y={y_ode:.2f} cm")
        robot_ui.update_joystick(xPos, yPos)
        robot_ui.update_positions(x_ode, y_ode)
        robot_ui.render()
        
        

main()


