#include "HolyBroOpticalFlow.h"
#include <Arduino.h>
#include <HardwareSerial.h>

HolyBroOpticalFlow::HolyBroOpticalFlow(HardwareSerial& serialPort) : port(serialPort) {}

void HolyBroOpticalFlow::begin(unsigned long baud, uint8_t rxPin, uint8_t txPin) {
      port.begin(baud, SERIAL_8N1, rxPin, txPin);
      lastUpdateTime = millis() / 1000.0f; // Initialize lastUpdateTime to the current time in seconds
    }

    bool HolyBroOpticalFlow::update() {
      static uint8_t buf[9];
      static uint8_t idx = 0;

      while (port.available() > 0) {
        uint8_t b = port.read();

        if (idx == 0 && b != HEADER) continue;
        buf[idx++] = b;

        if (idx == 9) {
          idx = 0;

          if (buf[8] != FOOTER) return false;

          uint8_t sum = 0;
          for (int i = 2; i <= 5; i++) sum += buf[i];
          if (sum != buf[6]) return false;

          dx = (int16_t)((buf[2] << 8) | buf[3]);
          dy = (int16_t)((buf[4] << 8) | buf[5]);
          quality = buf[7];

          float currentTime = millis() / 1000.0f; // Current time in seconds

          if (zeroing) {
            if (zeroingSamples == 0) {
              zeroingStartTime = currentTime;
            }

            zeroingAccumX += dx;
            zeroingAccumY += dy;
            zeroingSamples++;

            float elapsedTime = currentTime - zeroingStartTime;
            if (elapsedTime >= 3.0f) {
              if (zeroingSamples > 0) {
                driftOffsetX = zeroingAccumX / (float)zeroingSamples;
                driftOffsetY = zeroingAccumY / (float)zeroingSamples;
              } else {
                driftOffsetX = 0.0f;
                driftOffsetY = 0.0f;
              }

              zeroing = false;
              zeroingAccumX = 0.0f;
              zeroingAccumY = 0.0f;
              zeroingSamples = 0;
              distanceX = 0.0f;
              distanceY = 0.0f;
              velocityX = 0.0f;
              velocityY = 0.0f;
              lastUpdateTime = currentTime;
            }

            return true;
          }

          float correctedDx = dx - driftOffsetX;
          float correctedDy = dy - driftOffsetY;

          distanceX += correctedDx;
          distanceY += correctedDy;
          
          float deltaTime = currentTime - lastUpdateTime;
          if (deltaTime > 0) {
            velocityX = correctedDx / deltaTime;
            velocityY = correctedDy / deltaTime;
          } else {
            velocityX = 0.0f;
            velocityY = 0.0f;
          }
          lastUpdateTime = currentTime;

          return true;
        }
      }
      return false;
    }

    bool HolyBroOpticalFlow::zero() {
      dx = 0;
      dy = 0;
      quality = 0;
      distanceX = 0.0f;
      distanceY = 0.0f;
      velocityX = 0.0f;
      velocityY = 0.0f;
      driftOffsetX = 0.0f;
      driftOffsetY = 0.0f;
      zeroing = true;
      zeroingAccumX = 0.0f;
      zeroingAccumY = 0.0f;
      zeroingSamples = 0;
      zeroingStartTime = millis() / 1000.0f;
      lastUpdateTime = zeroingStartTime;
      return true;
    }

    bool HolyBroOpticalFlow::isZeroing() const { return zeroing; }

    float HolyBroOpticalFlow::getDistanceX() const { return distanceX; }
    float HolyBroOpticalFlow::getDistanceY() const { return distanceY; }
    int16_t HolyBroOpticalFlow::getDx() const { return dx; }
    int16_t HolyBroOpticalFlow::getDy() const { return dy; }
    uint8_t HolyBroOpticalFlow::getSqual() const { return quality; }
    bool HolyBroOpticalFlow::valid() const { return quality > 0; }

    float HolyBroOpticalFlow::getVelocityX() const { return velocityX; }
    float HolyBroOpticalFlow::getVelocityY() const { return velocityY; }