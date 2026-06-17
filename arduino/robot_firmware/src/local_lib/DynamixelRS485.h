#ifndef DYNAMIXEL_RS485_H
#define DYNAMIXEL_RS485_H

#include <Arduino.h>
#include <HardwareSerial.h>
#include <Dynamixel2Arduino.h>

class DynamixelRS485 {
public:
    DynamixelRS485(HardwareSerial& serialPort,
                   int rxPin,
                   int txPin,
                   uint32_t baudRate = 57600,
                   float protocolVersion = 2.0f);

    void begin();

    Dynamixel2Arduino& getDXL();
    HardwareSerial& getSerial();

    uint32_t getBaudRate() const;
    float getProtocolVersion() const;

private:
    HardwareSerial& serial;
    Dynamixel2Arduino dxl;
    int rx;
    int tx;
    uint32_t baud;
    float protocol;
};

#endif