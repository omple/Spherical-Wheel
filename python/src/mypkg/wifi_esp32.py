import socket
import time

class WifiUDP:
    def __init__(self, ssid, password, in_port, out_port):
        self.ssid = ssid
        self.password = password
        self.in_port = in_port
        self.out_port = out_port
        self.rx_sock = None
        self.tx_sock = None
        self.esp32_ip = "192.168.4.1"   # UNO R4 WiFi AP IP
        self._latest_command = (0.0, 0.0)
        self._last_command_send_time = 0.0
        self._command_send_interval = 0.02  # ~50 Hz command rate to match the Arduino loop

    def connect(self):
        self.rx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rx_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.rx_sock.bind(("0.0.0.0", self.in_port))
        self.rx_sock.settimeout(0.0)

        self.tx_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.tx_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.tx_sock.bind(("0.0.0.0", 0))
        return True

    def receive_data(self):
        if not self.rx_sock:
            print("Receive socket not initialized. Call connect() first.")
            return None, None, None

        latest_sample = None

        try:
            while True:
                try:
                    data, _ = self.rx_sock.recvfrom(1024)
                except (BlockingIOError, socket.timeout):
                    break

                if not data:
                    continue

                decoded_data = data.decode().strip()
                parts = decoded_data.split(',')
                if len(parts) != 3:
                    continue

                try:
                    latest_sample = (float(parts[0]), float(parts[1]), float(parts[2]))
                except ValueError:
                    continue

        except Exception as e:
            print(f"Error receiving UDP data: {e}")
            return None, None, None

        if latest_sample is not None:
            return latest_sample

        return None, None, None

    def send_data(self, target_velocity, target_angle):
        if self.tx_sock:
            self._latest_command = (target_velocity, target_angle)

            now = time.monotonic()
            if now - self._last_command_send_time < self._command_send_interval:
                return False

            try:
                data = f"{self._latest_command[0]},{self._latest_command[1]}".encode()
                self.tx_sock.sendto(data, (self.esp32_ip, self.out_port))
                self._last_command_send_time = now
                return True
            except Exception as e:
                print(f"Error sending UDP data: {e}")
        return False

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