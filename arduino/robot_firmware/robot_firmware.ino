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
WiFiToPC wifiToPC(WIFI_SSID, WIFI_PASSWORD, UDP_IN_PORT, UDP_OUT_PORT);M5StickControls m5Controls(25,200);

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
  if(m5Controls.loopCounter()){
    opticalFlow.update();
    wifiToPC.sendData(opticalFlow.getDistanceX(), opticalFlow.getDistanceY(), millis());

    // Receive velocity and angle data from Bluetooth
    float targetVelocity = 0.0f; 
    float targetAngle = 0.0f;
    bool zeroRequested = false;

    // Check for incoming UDP data
    wifiToPC.receiveData(targetVelocity, targetAngle, zeroRequested);

    if (zeroRequested) {
      opticalFlow.zero();
    }

    // Set the robot's velocity and angle, and update wheel speeds accordingly
    wheelKinematics.setRobotVelocity(targetVelocity, targetAngle);
    

    
  }

  if(m5Controls.screenLoopCounter()){
    float wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed;
    wheelKinematics.getWheelSpeeds(wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed);

    m5Controls.clearScreen();
    if (opticalFlow.isZeroing()) {
      m5Controls.printScreen("Zeroing...\nMeasuring drift for 3 sec");
    } else {
      m5Controls.printScreen("X: " + String(opticalFlow.getDistanceX()) + "\nY: " + String(opticalFlow.getDistanceY()) + "\nTime: " + String(millis()));
    }
    m5Controls.printScreen("\nMotor 1: " + String(wheelOneSpeed) + "\nMotor 2: " + String(wheelTwoSpeed) + "\nMotor 3: " + String(wheelThreeSpeed));

  }
  
}