#ifndef ARDUINO_LED_BOARD_H
#define ARDUINO_LED_BOARD_H

#include <Arduino.h>
#include <Arduino_LED_Matrix.h>

class ArduinoLEDBoard {
public:
	static constexpr uint8_t kWidth = 12;
	static constexpr uint8_t kHeight = 8;

	ArduinoLEDBoard();

	void begin();
	void clear();
	void show();

	void setLed(uint8_t column, uint8_t row, bool on);
	void setLedIndex(uint8_t ledIndex, bool on);
	void turnOn(uint8_t column, uint8_t row) { setLed(column, row, true); }
	void turnOff(uint8_t column, uint8_t row) { setLed(column, row, false); }

	void setColumnPercent(uint8_t column, uint8_t percent);
	void setColumnValue(uint8_t column, float value, float minValue, float maxValue);
	void setColumnsPercent(const uint8_t* percents, size_t count);
	void setColumnsValue(const float* values, size_t count, float minValue, float maxValue);

private:
	ArduinoLEDMatrix matrix;
	uint8_t canvas[kHeight][kWidth];

	void setCell(uint8_t column, uint8_t row, bool on);
	void render();
	static uint8_t clampPercent(int value);
};

#endif
