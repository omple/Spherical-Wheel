import hid
# 0x054c:0x09cc
val1 = 0x054c
val2 = 0x09cc

gamepad = hid.device()
gamepad.open(val1, val2)
gamepad.set_nonblocking(True)

while True:
    data = gamepad.read(64)
    if data:
        print(data)