#include "HolyBroOpticalFlow.h"
#include <Arduino.h>
#include <SoftwareSerial.h>

HolyBroOpticalFlow::HolyBroOpticalFlow(SoftwareSerial& serialPort)
  : port(serialPort) {}

void HolyBroOpticalFlow::begin(unsigned long baud) {
  port.begin(baud);
  port.listen();}

bool HolyBroOpticalFlow::update() {
  if (!port.available()) {
    return false;
  }

  uint8_t b = port.read();

  switch (state) {
    case WAIT_HEADER:
      if (b == 0xFE) {
        buffer[0] = b;
        index = 1;
        state = READ_FRAME;
      }
      break;

    case READ_FRAME:
      if (index == 0 || index >= FRAME_SIZE) {
        state = WAIT_HEADER;
        index = 0;
        frameValid = false;
        return false;
      }

      buffer[index++] = b;

      if (index == FRAME_SIZE) {
        state = WAIT_HEADER;
        index = 0;
        return parseFrame();
      }
      break;
  }

  return false;
}

int16_t HolyBroOpticalFlow::dx() const {
  return xMotion;
}

int16_t HolyBroOpticalFlow::dy() const {
  return yMotion;
}

uint8_t HolyBroOpticalFlow::squal() const {
  return surfaceQuality;
}

bool HolyBroOpticalFlow::valid() const {
  return frameValid;
}

bool HolyBroOpticalFlow::parseFrame() {
  if (false) {
    if (buffer[0] != 0xFE) return frameValid = false;
    if (buffer[1] != 0x04) return frameValid = false;
    if (buffer[8] != 0xAA) return frameValid = false;

    uint8_t checksum = 0;
    for (int i = 2; i <= 5; i++) {
      checksum += buffer[i];
    }

    if (checksum != buffer[6]) return frameValid = false;
  }
  xMotion = (int16_t)((buffer[2] << 8) | buffer[3]);
  yMotion = (int16_t)((buffer[4] << 8) | buffer[5]);
  surfaceQuality = buffer[7];

  return frameValid = true;
}