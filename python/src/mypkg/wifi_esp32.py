import socket


class WifiUDP:
    def __init__(self, ssid, password, port):
        self.ssid = ssid
        self.password = password
        self.port = port
        self.rx_sock = None
        self.tx_sock = None
        self.esp32_ip = "192.168.4.1"   # default ESP32 SoftAP IP

    def connect(self):
        self.rx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.rx_sock.bind(("0.0.0.0", self.port))

        self.tx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        return True

    def receive_data(self, xPos, yPos):
        if self.rx_sock:
            try:
                data, addr = self.rx_sock.recvfrom(1024)
                decoded_data = data.decode().strip()
                x_str, y_str = decoded_data.split(',')
                xPos[0] = float(x_str)
                yPos[0] = float(y_str)
                return True
            except Exception as e:
                print(f"Error receiving UDP data: {e}")
        return False

    def send_data(self, target_velocity, target_angle):
        if self.tx_sock:
            try:
                data = f"{target_velocity},{target_angle}".encode()
                self.tx_sock.sendto(data, (self.esp32_ip, self.port))
            except Exception as e:
                print(f"Error sending UDP data: {e}")

    def disconnect(self):
        if self.rx_sock:
            self.rx_sock.close()
            self.rx_sock = None
        if self.tx_sock:
            self.tx_sock.close()
            self.tx_sock = None