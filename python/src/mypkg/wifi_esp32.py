import socket

class WifiUDP:

    def __init__(self, ssid, password, port):
        self.ssid = ssid
        self.password = password
        self.port = port
        self.sock = None

    def connect(self):
        # For simplicity, we assume the ESP32 is already connected to WiFi
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("0.0.0.0", self.port))
        return True

    def receive_data(self, xPos, yPos):
        if self.sock:
            try:
                data, _ = self.sock.recvfrom(1024)
                decoded_data = data.decode()
                x_str, y_str = decoded_data.split(',')
                xPos[0] = float(x_str)
                yPos[0] = float(y_str)
                return True
            except Exception as e:
                print(f"Error receiving UDP data: {e}")
        return False
        
    
    def send_data(self, target_velocity, target_angle):
        if self.sock:
            try:
                data = f"{target_velocity},{target_angle}".encode()
                self.sock.sendto(data, ('<broadcast>', self.port))
            except Exception as e:
                print(f"Error sending UDP data: {e}")

    def disconnect(self):
        if self.sock:
            self.sock.close()
            self.sock = None
