import serial
class SerialBluetooth:
    def __init__(self, port, baudrate):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None

    def connect(self):
        self.serial_connection = serial.Serial(self.port, self.baudrate)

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