import hid

class Controller:

    def __init__(self, vendor_id, product_id):
        self.vendor_id = vendor_id
        self.product_id = product_id
        
    def start(self):
        try:
            self.device = hid.device()
            self.device.open(self.vendor_id, self.product_id)
            self.device.set_nonblocking(True)
        except Exception as e:
            print(f"Failed to open device: {e}")
            self.device = None

    def read(self, size=64):
        if self.device:
            return self.device.read(size)
        return None

    def close(self):
        if self.device:
            self.device.close()