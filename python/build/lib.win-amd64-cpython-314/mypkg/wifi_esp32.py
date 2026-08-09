import socket

class WifiUDP:
    def __init__(self, ssid, password, in_port, out_port):
        self.ssid = ssid
        self.password = password
        self.in_port = in_port
        self.out_port = out_port
        self.rx_sock = None
        self.tx_sock = None
        self.esp32_ip = "192.168.4.1"   # ESP32 remote IP

    def connect(self):
        self.rx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.rx_sock.bind(("0.0.0.0", self.in_port))
        self.rx_sock.settimeout(0.06)

        self.tx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.tx_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.tx_sock.bind(("0.0.0.0", self.out_port))
        self.tx_sock.settimeout(0.06)
        return True

    def receive_data(self):
        if not self.rx_sock:
            print("Receive socket not initialized. Call connect() first.")
            return None, None, None

        try:
            data, addr = self.rx_sock.recvfrom(1024)
            decoded_data = data.decode().strip()
            x_str, y_str, time_stamp = decoded_data.split(',')
            return float(x_str), float(y_str), float(time_stamp)

        except socket.timeout:
            print("UDP receive timed out. No data received.")
            return None, None, None

        except Exception as e:
            print(f"Error receiving UDP data: {e}")
            return None, None, None

    def send_data(self, target_velocity, target_angle):
        if self.tx_sock:
            try:
                data = f"{target_velocity},{target_angle}".encode()
                self.tx_sock.sendto(data, (self.esp32_ip, self.out_port))
            except Exception as e:
                print(f"Error sending UDP data: {e}")

    def send_command(self, command):
        if self.tx_sock:
            try:
                self.tx_sock.sendto(command.encode(), (self.esp32_ip, self.out_port))
            except Exception as e:
                print(f"Error sending UDP command: {e}")

    def disconnect(self):
        if self.rx_sock:
            self.rx_sock.close()
            self.rx_sock = None
        if self.tx_sock:
            self.tx_sock.close()
            self.tx_sock = None