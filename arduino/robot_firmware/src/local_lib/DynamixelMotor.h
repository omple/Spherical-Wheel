#ifndef DYNAMIXEL_MOTOR_H
#define DYNAMIXEL_MOTOR_H

#include <Arduino.h>
#include "DynamixelRS485.h"

class DynamixelMotor {
public:
    DynamixelMotor(DynamixelRS485& bus, uint8_t motorId, float maxRpm = 29.0f);

    bool beginVelocityMode();
    bool setTorque(bool enabled);
    bool setVelocityRPM(float rpm);
    bool setNormalizedSpeed(float normalized);
    bool stop();

    uint8_t getId() const;
    float getMaxRpm() const;

private:
    DynamixelRS485& rs485;
    uint8_t id;
    float maxRPM;

    float clampFloat(float value, float minValue, float maxValue);
};

#endif