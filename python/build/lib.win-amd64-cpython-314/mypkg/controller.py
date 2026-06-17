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

    def write(self, data: bytes):
        if self.connected:
            return mypkg.write(data)
        return None

    def close(self):
        if self.connected:
            mypkg.close()
            self.connected = False