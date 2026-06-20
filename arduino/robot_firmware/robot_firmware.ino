#include <Arduino.h>
#include "src/local_lib/DynamixelMotor.h"
#include "src/local_lib/DynamixelRS485.h"
#include "src/local_lib/WiFiToPC.h"
//#include "HolyBroOpticalFlow.h"
#include "WheelKinematics.h"
#include "config.h"
#include "M5StickControls.h"
#include <SoftwareSerial.h>


// Global objects
WheelKinematics wheelKinematics(WHEEL_RADIUS, MAX_RPM);
WiFiToPC wifiToPC(WIFI_SSID, WIFI_PASSWORD, WIFI_UDP_PORT);
M5StickControls m5Controls;
SoftwareSerial opticalFlowSerial(FLOW_SENSOR_RX, FLOW_SENSOR_TX);
//HolyBroOpticalFlow opticalFlow(opticalFlowSerial);



// Dynamixel motor setup
DynamixelRS485 dxlBus(DXL_SERIAL, DYNAMIXEL_RX_PIN, DYNAMIXEL_TX_PIN, DYNAMIXEL_BAUD_RATE, DYNAMIXEL_PROTOCOL_VERSION);
DynamixelMotor motor1(dxlBus, 1, MAX_RPM);
DynamixelMotor motor2(dxlBus, 2, MAX_RPM);
DynamixelMotor motor3(dxlBus, 3, MAX_RPM);

void setup() {
  // Put your setup code here, to run once.
  m5Controls.init();

  //opticalFlow.begin(FLOW_BAUD_RATE);

  m5Controls.clearScreen();
  m5Controls.printScreen("Initializing...");
  delay(1000);
  
  //bluetooth.begin(BLUETOOTH_DEVICE_NAME);
  dxlBus.begin();
  motor1.beginVelocityMode();
  motor1.setTorque(true);
  motor2.beginVelocityMode();
  motor2.setTorque(true);
  motor3.beginVelocityMode();
  motor3.setTorque(true);

  delay(1000);

  m5Controls.clearScreen();
  m5Controls.printScreen("Setup Complete");

  wifiToPC.begin();
  Serial.begin(9600);
}

void loop() {
  // Put your main code here, to run repeatedly:
  //opticalFlow.update();

  // Receive velocity and angle data from Bluetooth
  float targetVelocity = 0.0f; 
  float targetAngle = 0.0f;

  

  // Check for incoming UDP data
  wifiToPC.receiveData(targetVelocity, targetAngle);

  // Set the robot's velocity and angle, and update wheel speeds accordingly
  wheelKinematics.setRobotVelocity(targetVelocity, targetAngle);
  float wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed;
  wheelKinematics.getWheelSpeeds(wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed);
  motor1.setVelocityRPM(wheelOneSpeed);
  motor2.setVelocityRPM(wheelTwoSpeed);
  motor3.setVelocityRPM(wheelThreeSpeed);

  if(m5Controls.loopCounter()){
    m5Controls.clearScreen();
    m5Controls.printScreen("W1: " + String(wheelOneSpeed) + "W2: " + String(wheelTwoSpeed) + "W3: " + String(wheelThreeSpeed));
    float kinVelocity, kinAngle;
    wheelKinematics.getRobotVelocity(kinVelocity, kinAngle);
    m5Controls.printScreen("Target Velocity: " + String(kinVelocity) + "\nTarget Angle: " + String(kinAngle));
    //m5Controls.printScreen("Optical Flow - dx: " + String(opticalFlow.dx()) + " dy: " + String(opticalFlow.dy()) + " squal: " + String(opticalFlow.squal()));
  }
}