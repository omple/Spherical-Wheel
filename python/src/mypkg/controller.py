import time

try:
    from mypkg.hidwrap import close as hid_close
    from mypkg.hidwrap import open as hid_open
    from mypkg.hidwrap import read as hid_read
    from mypkg.hidwrap import write as hid_write
except ImportError:
    from hidwrap import close as hid_close
    from hidwrap import open as hid_open
    from hidwrap import read as hid_read
    from hidwrap import write as hid_write


class Controller:
    def __init__(self, vendor_id, product_id):
        self.vendor_id = vendor_id
        self.product_id = product_id
        self.connected = False

    def connect(self, timeout=10.0):
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            try:
                if hid_open(self.vendor_id, self.product_id):
                    self.connected = True
                    return True
            except OSError:
                pass

            time.sleep(0.25)
        return False

    def read(self, size=64):
        if self.connected:
            return hid_read(size)
        return None
    
    def map_val(self, x, in_min, in_max, out_min, out_max):
        if self.connected:
            return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min
        return None

    def print_raw_data(self):
        if self.connected:
            data = self.read(64)
            if data:
                print("Raw Data:", data)
        print("No data received.")

        #Z totally 64 values will be given by the controller, but we only need the joystick
        #Z the joystick values would be 2 (x), 3(y)

    def get_left_stick(self):
        if self.connected:
            data_x = self.read(2)
            data_y = self.read(3)
            if data_x and data_y:   #Z convert byte to numbers 
                xPos = int.from_bytes(data_x, byteorder='little', signed=False)
                yPos = int.from_bytes(data_y, byteorder='little', signed=False)
            #print(f"Raw Left Stick Data: x={xPos}, y={yPos}")

#Z mapping the values to smaller limits from -1 to 1. 
                xPos = self.map_val(1.0 * xPos, 1, 66000 , -1.0, 1.0)
                yPos = self.map_val(1.0 * yPos, 16800000, 19000, -1.0, 1.0)
                return xPos, yPos
            return 0.0,0.0
        return 0.0, 0.0

    def write(self, data: bytes):
        if self.connected:
            return hid_write(data)
        return None

    def close(self):
        if self.connected:
            hid_close()
            self.connected = False