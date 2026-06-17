import time
import serial
from serial.tools import list_ports


class SerialBluetooth:
    def __init__(self, port, baudrate):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None

    def _find_port(self):
        if self.port:
            return self.port

        for p in list_ports.comports():
            if "Bluetooth" in p.description or "Standard Serial over Bluetooth link" in p.description:
                return p.device
        return None

    def connect(self, timeout=10.0):
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            port = self._find_port()
            if not port:
                time.sleep(0.25)
                continue

            try:
                self.ser = serial.Serial(port, self.baudrate, timeout=0.5)
                time.sleep(0.2)

                self.ser.reset_input_buffer()
                self.ser.write(b"PING\n")
                reply = self.ser.readline()

                if reply.strip() == b"ACK":
                    return True

                self.ser.close()
                self.ser = None

            except serial.SerialException:
                pass

            time.sleep(0.25)

        return False

    def disconnect(self):
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
    
    def send_data(self, data):
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.write(data.encode())
    
    def receive_data(self):
        if self.serial_connection and self.serial_connection.is_open:
            return self.serial_connection.readline().decode().strip()
        return None