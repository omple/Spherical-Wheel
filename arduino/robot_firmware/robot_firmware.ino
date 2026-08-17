#include <Arduino.h>
#include "src/local_lib/DynamixelMotor.h"
#include "src/local_lib/DynamixelRS485.h"
#include "src/local_lib/WiFiToPC.h"
#include "src/local_lib/HolyBroOpticalFlow.h"
#include "ArduinoLEDBoard.h"
#include "WheelKinematics.h"
#include "config.h"
#include <HardwareSerial.h>
#include <SoftwareSerial.h>
#include <cmath>

// Dynamixel motor setup
DynamixelRS485 dxlBus(DXL_SERIAL, DYNAMIXEL_RX_PIN, DYNAMIXEL_TX_PIN, DYNAMIXEL_BAUD_RATE, DYNAMIXEL_PROTOCOL_VERSION);
DynamixelMotor motor1(dxlBus, 1, MAX_RPM);
DynamixelMotor motor2(dxlBus, 2, MAX_RPM);
DynamixelMotor motor3(dxlBus, 3, MAX_RPM);

SoftwareSerial flowSerial(FLOW_SENSOR_RX, FLOW_SENSOR_TX);

// Global objects
WheelKinematics wheelKinematics(WHEEL_RADIUS, MAX_RPM, motor1, motor2, motor3);
WiFiToPC wifiToPC(WIFI_SSID, WIFI_PASSWORD, UDP_IN_PORT, UDP_OUT_PORT);
ArduinoLEDBoard ledBoard;

HolyBroOpticalFlow opticalFlow(FLOW_SERIAL);

float targetVelocity = 0.0f;
float targetAngle = 0.0f;
bool zeroRequested = false;
int updateCounter = 0;
const unsigned long updateIntervalMs = 20;  // ~50 Hz control loop on the UNO R4 WiFi
unsigned long nextUpdateMs = 0;

float normalizeToPercent(float value, float maxAbsValue) {
  if (maxAbsValue <= 0.0f) {
    return 0.0f;
  }

  float percent = fabs(value) / maxAbsValue * 100.0f;
  if (percent > 100.0f) {
    percent = 100.0f;
  }

  return percent;
}

void setup() {
  // Put your setup code here, to run once.
  flowSerial.begin(FLOW_BAUD_RATE);
  opticalFlow.begin();
  ledBoard.begin();
  
  //bluetooth.begin(BLUETOOTH_DEVICE_NAME);
  dxlBus.begin();
  motor1.beginVelocityMode();
  motor1.setTorque(false);
  motor2.beginVelocityMode();
  motor2.setTorque(false);
  motor3.beginVelocityMode();
  motor3.setTorque(false);

  delay(1000);

  wifiToPC.begin();
  Serial.begin(9600);
  nextUpdateMs = millis() + updateIntervalMs;
}

void loop() {
  // Put your main code here, to run repeatedly:
  unsigned long now = millis();

  if ((long)(now - nextUpdateMs) >= 0) {
    opticalFlow.update();
    wifiToPC.sendData(opticalFlow.getDistanceX(), opticalFlow.getDistanceY(), now);

    // Receive the latest motor command and keep the previous values if no packet arrives.
    wifiToPC.receiveData(targetVelocity, targetAngle, zeroRequested);

    if (zeroRequested) {
      opticalFlow.zero();
      zeroRequested = false;
    }

    // Apply the current motor command separately from the sensor telemetry update.
    if(!isnan(targetVelocity) && !isnan(targetAngle)) {
      wheelKinematics.setRobotVelocity(targetVelocity, targetAngle);
    }

    float wheelOneSpeed = 0.0f;
    float wheelTwoSpeed = 0.0f;
    float wheelThreeSpeed = 0.0f;
    wheelKinematics.getWheelSpeeds(wheelOneSpeed, wheelTwoSpeed, wheelThreeSpeed);

    float sensorVelocityX = opticalFlow.getVelocityX();
    float sensorVelocityY = opticalFlow.getVelocityY();
    
    
    
    if(updateCounter >= 0){

      uint8_t columns[6];
      columns[0] = static_cast<uint8_t>(normalizeToPercent(wheelOneSpeed, MAX_RPM) + 0.5f);
      columns[1] = static_cast<uint8_t>(normalizeToPercent(wheelTwoSpeed, MAX_RPM) + 0.5f);
      columns[2] = static_cast<uint8_t>(normalizeToPercent(wheelThreeSpeed, MAX_RPM) + 0.5f);
      columns[3] = static_cast<uint8_t>(normalizeToPercent(sensorVelocityX, 500.0f) + 0.5f);
      columns[4] = static_cast<uint8_t>(normalizeToPercent(sensorVelocityY, 500.0f) + 0.5f);
      columns[5] = ((now / 250UL) % 2 == 0) ? 100 : 0;

      ledBoard.setColumnsPercent(columns, 6);
      updateCounter = 0;

      Serial.println(targetVelocity);
    }else{
      updateCounter++;
    }

    nextUpdateMs += updateIntervalMs;
    if ((long)(now - nextUpdateMs) >= 0) {
      // The loop ran too long, so skip missed ticks and resync to the next slot.
      nextUpdateMs = now + updateIntervalMs;
    }
  }

  now = millis();
  if ((long)(nextUpdateMs - now) > 0) {
    delay(nextUpdateMs - now);
  }
  
}