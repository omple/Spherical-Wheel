#ifndef HOLYBROOPTICALFLOW_H
#define HOLYBROOPTICALFLOW_H

#include <Arduino.h>
#include <SoftwareSerial.h>

class HolyBroOpticalFlow {
public:
  HolyBroOpticalFlow(SoftwareSerial& serialPort);

  void begin(unsigned long baud);
  bool update();

  int16_t dx() const;
  int16_t dy() const;
  uint8_t squal() const;
  bool valid() const;

private:
  SoftwareSerial& port;

  static const uint8_t FRAME_SIZE = 9;
  uint8_t buffer[FRAME_SIZE];

  enum ParseState {
    WAIT_HEADER,
    READ_FRAME
  };

  ParseState state = WAIT_HEADER;
  uint8_t index = 0;

  int16_t xMotion = 0;
  int16_t yMotion = 0;
  uint8_t surfaceQuality = 0;
  bool frameValid = false;

  bool parseFrame();
};

#endif