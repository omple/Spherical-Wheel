#include "DynamixelRS485.h"

/// @brief Constructor for the DynamixelRS485 class, initializes the serial port, RX and TX pins, baud rate, and protocol version.
/// @param serialPort The HardwareSerial object to use for communication.
/// @param rxPin The RX pin number for the serial communication.
/// @param txPin The TX pin number for the serial communication.
/// @param baudRate The baud rate for the serial communication (default is 57600).
/// @param protocolVersion The protocol version for the Dynamixel motors (default is 2.0).
DynamixelRS485::DynamixelRS485(HardwareSerial& serialPort,
                               int rxPin,
                               int txPin,
                               uint32_t baudRate,
                               float protocolVersion)
    : serial(serialPort),
      dxl(serialPort),
      rx(rxPin),
      tx(txPin),
      baud(baudRate),
      protocol(protocolVersion) {
}

/// @brief Initializes the DynamixelRS485 communication.
void DynamixelRS485::begin() {
#if defined(ARDUINO_ARCH_RENESAS)
    serial.begin(baud, SERIAL_8N1);
#else
    serial.begin(baud, SERIAL_8N1, rx, tx);
#endif
    dxl.begin(baud);
    dxl.setPortProtocolVersion(protocol);
}

/// @brief Gets a reference to the Dynamixel2Arduino object.
/// @return A reference to the Dynamixel2Arduino object.
Dynamixel2Arduino& DynamixelRS485::getDXL() {
    return dxl;
}

/// @brief Gets a reference to the HardwareSerial object used for communication.
/// @return A reference to the HardwareSerial object.
HardwareSerial& DynamixelRS485::getSerial() {
    return serial;
}

/// @brief Gets the baud rate used for communication.
/// @return Returns the baud rate.
uint32_t DynamixelRS485::getBaudRate() const {
    return baud;
}

/// @brief Gets the protocol version used for communication.
/// @return Returns the protocol version.
float DynamixelRS485::getProtocolVersion() const {
    return protocol;
}