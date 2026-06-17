from controller import Controller
from serial_communication import SerialCommunication

controller = Controller(vendor_id=0x054c, product_id=0x09cc)


def main():
    controller.start()
