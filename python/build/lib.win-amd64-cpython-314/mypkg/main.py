import toml
from controller import Controller
from serial_bluetooth import SerialBluetooth

with open('config.toml', 'r') as f:
    config = toml.load(f)

controller = Controller(vendor_id=config['controller']['vendor_id'], product_id=config['controller']['product_id'])
serial_bluetooth = SerialBluetooth(port=config['bluetooth']['port'], baudrate=config['bluetooth']['baudrate'])

def connect_all(controller, serial_bluetooth):
    if not controller.connect(timeout=8):
        raise TimeoutError("Controller did not connect")

    if not serial_bluetooth.connect(timeout=8):
        raise TimeoutError("Bluetooth serial did not connect")

    return True

def main():
    connect_all(controller, serial_bluetooth)

main()


