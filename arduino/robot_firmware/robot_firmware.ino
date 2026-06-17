#include <Arduino.h>
#include "src/local_lib/DynamixelMotor.h"
#include "src/local_lib/DynamixelRS485.h"
#include "WheelKinematics.h"
#include "config.h"
#include "BluetoothToPC.h"

// Global objects
WheelKinematics wheelKinematics(WHEEL_RADIUS, MAX_RPM);
BluetoothToPC bluetooth;

// Dynamixel motor setup
DynamixelRS485 dxlBus(DXL_SERIAL, DYNAMIXEL_RX_PIN, DYNAMIXEL_TX_PIN, DYNAMIXEL_BAUD_RATE, DYNAMIXEL_PROTOCOL_VERSION);
DynamixelMotor motor1(dxlBus, 1, MAX_RPM);
DynamixelMotor motor2(dxlBus, 2, MAX_RPM);
DynamixelMotor motor3(dxlBus, 3, MAX_RPM);

void setup() {
  // Put your setup code here, to run once.
  dxlBus.begin();
  motor1.beginVelocityMode();
  motor2.beginVelocityMode();
  motor3.beginVelocityMode();
  bluetooth.begin(BLUETOOTH_DEVICE_NAME);
}

void loop() {
  // Put your main code here, to run repeatedly:

  // Receive velocity and angle data from Bluetooth
  float targetVelocity = 0.0f; 
  float targetAngle = 0.0f;
  bluetooth.receiveVelocityData(targetVelocity, targetAngle);

  // Set the robot's velocity and angle, and update wheel speeds accordingly
  wheelKinematics.setRobotVelocity(targetVelocity, targetAngle);
  float wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed;
  wheelKinematics.getWheelSpeeds(wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed);
  motor1.setVelocityRPM(wheelOneSpeed);
  motor2.setVelocityRPM(wheelTwoSpeed);
  motor3.setVelocityRPM(wheelThreeSpeed);
}