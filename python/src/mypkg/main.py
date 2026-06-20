from math import atan2

import toml
from controller import Controller
from serial_bluetooth import SerialBluetooth
from wifi_esp32 import WifiUDP

with open('config.toml', 'r') as f:
    config = toml.load(f)

controller = Controller(vendor_id=config['controller']['vendor_id'], product_id=config['controller']['product_id'])
wifi_esp32 = WifiUDP(ssid=config['wifi']['ssid'], password=config['wifi']['password'], port=config['wifi']['udp_port'])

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
        if xPos is not None and yPos is not None:
            velocity = (xPos**2 + yPos**2)**0.5
            angle = (180 / 3.14159) * atan2(yPos, xPos)
            wifi_esp32.send_data(velocity, angle)

main()


