import toml
from controller import Controller
from serial_bluetooth import SerialBluetooth

with open('config.toml', 'r') as f:
    config = toml.load(f)

controller = Controller(vendor_id=config['controller']['vendor_id'], product_id=config['controller']['product_id'])
serial_bluetooth = SerialBluetooth(port=config['bluetooth']['port'], baudrate=config['bluetooth']['baudrate'])

def main():
    controller.start()
    serial_bluetooth.start()


