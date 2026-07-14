#include <Arduino.h>
#include "src/local_lib/DynamixelMotor.h"
#include "src/local_lib/DynamixelRS485.h"
#include "src/local_lib/WiFiToPC.h"
#include "src/local_lib/HolyBroOpticalFlow.h"
#include "WheelKinematics.h"
#include "config.h"
#include "M5StickControls.h"
#include <HardwareSerial.h>

// Dynamixel motor setup
DynamixelRS485 dxlBus(DXL_SERIAL, DYNAMIXEL_RX_PIN, DYNAMIXEL_TX_PIN, DYNAMIXEL_BAUD_RATE, DYNAMIXEL_PROTOCOL_VERSION);
DynamixelMotor motor1(dxlBus, 1, MAX_RPM);
DynamixelMotor motor2(dxlBus, 2, MAX_RPM);
DynamixelMotor motor3(dxlBus, 3, MAX_RPM);

// Global objects
WheelKinematics wheelKinematics(WHEEL_RADIUS, MAX_RPM, motor1, motor2, motor3);
WiFiToPC wifiToPC(WIFI_SSID, WIFI_PASSWORD, UDP_IN_PORT, UDP_OUT_PORT);
M5StickControls m5Controls;

HolyBroOpticalFlow opticalFlow(FLOW_SERIAL);

void setup() {
  // Put your setup code here, to run once.
  m5Controls.init();

  opticalFlow.begin(FLOW_BAUD_RATE, FLOW_SENSOR_RX, FLOW_SENSOR_TX);

  m5Controls.clearScreen();
  m5Controls.printScreen("Initializing...");
  delay(1000);
  
  //bluetooth.begin(BLUETOOTH_DEVICE_NAME);
  dxlBus.begin();
  motor1.beginVelocityMode();
  motor1.setTorque(false);
  motor2.beginVelocityMode();
  motor2.setTorque(false);
  motor3.beginVelocityMode();
  motor3.setTorque(false);

  delay(1000);

  m5Controls.clearScreen();
  m5Controls.printScreen("Setup Complete");
  delay(2000);
  m5Controls.clearScreen();
  wifiToPC.begin();
  Serial.begin(9600);
}

void loop() {
  // Put your main code here, to run repeatedly:
  if(m5Controls.isButtonAPressed()){
    opticalFlow.zero();
  }

  opticalFlow.update();
  wifiToPC.sendData(opticalFlow.getDistanceX(), opticalFlow.getDistanceY());

  // Receive velocity and angle data from Bluetooth
  float targetVelocity = 0.0f; 
  float targetAngle = 0.0f;

  

  // Check for incoming UDP data
  wifiToPC.receiveData(targetVelocity, targetAngle);

  // Set the robot's velocity and angle, and update wheel speeds accordingly
  wheelKinematics.setRobotVelocity(targetVelocity, targetAngle);
  float wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed;
  wheelKinematics.getWheelSpeeds(wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed);

  delay(50);
  /*
  if(m5Controls.loopCounter()){
    m5Controls.clearScreen();
    m5Controls.printScreen("W1: " + String(wheelOneSpeed) + "W2: " + String(wheelTwoSpeed) + "W3: " + String(wheelThreeSpeed));
    float kinVelocity, kinAngle;
    wheelKinematics.getRobotVelocity(kinVelocity, kinAngle);
    m5Controls.printScreen("Target Velocity: " + String(kinVelocity) + "\nTarget Angle: " + String(kinAngle));
    m5Controls.printScreen("Position X: " + String(opticalFlow.getDistanceX()) + " Y: " + String(opticalFlow.getDistanceY()));
  }
  */
}