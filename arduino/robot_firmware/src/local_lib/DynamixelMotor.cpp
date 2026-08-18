// #Z - Introdicing the communication between Arduino and Dynamiel with RS485

#include "DynamixelMotor.h"

/// @brief Constructor for the DynamixelMotor class.
/// @param bus Reference to the DynamixelRS485 bus.
/// @param motorId The ID of the Dynamixel motor.
/// @param maxRpm The maximum RPM of the motor.
DynamixelMotor::DynamixelMotor(DynamixelRS485& bus, uint8_t motorId, float maxRpm)
    : rs485(bus), id(motorId), maxRPM(maxRpm) {
}

// #Z - Normal Dynamixel library:

/// @brief Initializes the motor in velocity control mode.
/// @return True if successful, false otherwise.
bool DynamixelMotor::beginVelocityMode() {
    Dynamixel2Arduino& dxl = rs485.getDXL();

    bool ok = true;
    ok &= dxl.torqueOff(id);
    ok &= dxl.setOperatingMode(id, OP_VELOCITY);
    ok &= dxl.torqueOn(id);

    return ok;
}

// #Z - Simplifying the dynamixel library here,
// #Z - for putting on coast mode, 
// #Z - when the motor is needed, it would be True >> ON, When do not need, it would be false >> Off

/// @brief Enables or disables the torque of the motor.
/// @param enabled True to enable torque, false to disable.
/// @return True if successful, false otherwise.
bool DynamixelMotor::setTorque(bool enabled) {
    Dynamixel2Arduino& dxl = rs485.getDXL();
    return enabled ? dxl.torqueOn(id) : dxl.torqueOff(id);
}

// #Z - original library for maxrpm
/// @brief Sets the velocity of the motor in RPM.
/// @param rpm The desired velocity in RPM.
/// @return True if successful, false otherwise.
bool DynamixelMotor::setVelocityRPM(float rpm) {
    Dynamixel2Arduino& dxl = rs485.getDXL();
    float clamped = clampFloat(rpm, -maxRPM, maxRPM);
    return dxl.setGoalVelocity(id, clamped, UNIT_RPM);
}

// #Z - simplified version: to change rpm to float numbers from 0-1 (min-max)
// #Z - (-1, 0) >> in a reverse direction, (0, 1) >> in a forward direction

/// @brief Sets the normalized speed of the motor, where -1.0 corresponds to full reverse and 1.0 corresponds to full forward.
/// @param normalized The normalized speed value.
/// @return True if successful, false otherwise.
bool DynamixelMotor::setNormalizedSpeed(float normalized) {
    float clamped = clampFloat(normalized, -1.0f, 1.0f);
    return setVelocityRPM(clamped * maxRPM);
}

// #Z - stop command >> rpm=0

/// @brief Stops the motor by setting its velocity to zero.
/// @return True if successful, false otherwise.
bool DynamixelMotor::stop() {
    return rs485.getDXL().setGoalVelocity(id, 0.0f, UNIT_RPM);
}
/// @brief Gets the ID of the motor.
/// @return The motor ID.
uint8_t DynamixelMotor::getId() const {
    return id;
}

/// @brief Gets the maximum RPM of the motor.
/// @return The maximum RPM.
float DynamixelMotor::getMaxRpm() const {
    return maxRPM;
}

// #Z - to make sure the value do not exceed the min and max rpm values, and to avoid any damage to the motor

/// @brief Clamps a float value between a minimum and maximum value.
/// @param value The value to clamp.
/// @param minValue The minimum value.
/// @param maxValue The maximum value.
/// @return The clamped value.
float DynamixelMotor::clampFloat(float value, float minValue, float maxValue) {
    if (value < minValue) return minValue;
    if (value > maxValue) return maxValue;
    return value;
}