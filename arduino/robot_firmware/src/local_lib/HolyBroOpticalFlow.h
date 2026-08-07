#ifndef HOLYBROOPTICALFLOW_H
#define HOLYBROOPTICALFLOW_H

#include <Arduino.h>
#include <HardwareSerial.h>

class HolyBroOpticalFlow {
public:
  HolyBroOpticalFlow(HardwareSerial& serialPort);

  void begin(unsigned long baud, uint8_t rxPin, uint8_t txPin);
  bool update();

  int16_t getDx() const;
  int16_t getDy() const;
  uint8_t getSqual() const;
  bool valid() const;
  bool zero();
  bool isZeroing() const;
  float getDistanceX() const;
  float getDistanceY() const;
  float getVelocityX() const;
  float getVelocityY() const;

private:
  HardwareSerial& port;

  const uint8_t HEADER = 0xFE;
  const uint8_t FOOTER = 0xAA;

  static const uint8_t FRAME_SIZE = 9;
  uint8_t buffer[FRAME_SIZE];

  int16_t dx = 0;
  int16_t dy = 0;
  uint8_t quality = 0;

  float distanceX = 0.0f;
  float distanceY = 0.0f;

  float velocityX = 0.0f;
  float velocityY = 0.0f;

  float lastUpdateTime = 0.0f;
  bool zeroing = false;
  float zeroingStartTime = 0.0f;
  float zeroingAccumX = 0.0f;
  float zeroingAccumY = 0.0f;
  unsigned long zeroingSamples = 0;
  float driftOffsetX = 0.0f;
  float driftOffsetY = 0.0f;
};

#endif