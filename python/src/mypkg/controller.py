import time
import mypkg


class Controller:
    def __init__(self, vendor_id, product_id):
        self.vendor_id = vendor_id
        self.product_id = product_id
        self.connected = False

    def connect(self, timeout=10.0):
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            try:
                if mypkg.open(self.vendor_id, self.product_id):
                    self.connected = True
                    return True
            except OSError:
                pass

            time.sleep(0.25)

        return False

    def read(self, size=64):
        if self.connected:
            return mypkg.read(size)
        return None
    
    def map_val(self, x, in_min, in_max, out_min, out_max):
        return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


    def get_left_stick(self):
        data_x = self.read(1)
        data_y = self.read(2)
        if data_x and data_y:
            xPos = int.from_bytes(data_x, byteorder='little', signed=True)
            yPos = int.from_bytes(data_y, byteorder='little', signed=True)

            xPos = self.map_val(1.0 * xPos, 0, 255, -1.0, 1.0)
            yPos = self.map_val(1.0 * yPos, 0, 255, -1.0, 1.0)
            return xPos, yPos
        return None, None

    def write(self, data: bytes):
        if self.connected:
            return mypkg.write(data)
        return None

    def close(self):
        if self.connected:
            mypkg.close()
            self.connected = False