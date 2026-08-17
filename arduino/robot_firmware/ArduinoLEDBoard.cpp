#include "ArduinoLEDBoard.h"

#include <string.h>

ArduinoLEDBoard::ArduinoLEDBoard() {
	memset(canvas, 0, sizeof(canvas));
}

void ArduinoLEDBoard::begin() {
	matrix.begin();
	clear();
}

void ArduinoLEDBoard::clear() {
	memset(canvas, 0, sizeof(canvas));
	render();
}

void ArduinoLEDBoard::show() {
	render();
}

void ArduinoLEDBoard::setLed(uint8_t column, uint8_t row, bool on) {
	if (column >= kWidth || row >= kHeight) {
		return;
	}

	setCell(column, row, on);
	render();
}

void ArduinoLEDBoard::setLedIndex(uint8_t ledIndex, bool on) {
	if (ledIndex >= (kWidth * kHeight)) {
		return;
	}

	const uint8_t row = ledIndex / kWidth;
	const uint8_t column = ledIndex % kWidth;
	setCell(column, row, on);
	render();
}

void ArduinoLEDBoard::setColumnPercent(uint8_t column, uint8_t percent) {
	if (column >= kWidth) {
		return;
	}

	percent = clampPercent(percent);
	const uint8_t litRows = static_cast<uint8_t>((percent * kHeight + 50) / 100);

	for (uint8_t row = 0; row < kHeight; ++row) {
		canvas[row][column] = 0;
	}

	for (uint8_t i = 0; i < litRows; ++i) {
		canvas[kHeight - 1 - i][column] = 1;
	}

	render();
}

void ArduinoLEDBoard::setColumnValue(uint8_t column, float value, float minValue, float maxValue) {
	if (maxValue <= minValue) {
		setColumnPercent(column, 0);
		return;
	}

	float normalized = (value - minValue) / (maxValue - minValue);
	if (normalized < 0.0f) {
		normalized = 0.0f;
	} else if (normalized > 1.0f) {
		normalized = 1.0f;
	}

	setColumnPercent(column, static_cast<uint8_t>(normalized * 100.0f + 0.5f));
}

void ArduinoLEDBoard::setColumnsPercent(const uint8_t* percents, size_t count) {
	clear();

	if (percents == nullptr) {
		return;
	}

	const size_t limit = count < kWidth ? count : kWidth;
	for (size_t column = 0; column < limit; ++column) {
		const uint8_t percent = clampPercent(percents[column]);
		const uint8_t litRows = static_cast<uint8_t>((percent * kHeight + 50) / 100);

		for (uint8_t i = 0; i < litRows; ++i) {
			canvas[kHeight - 1 - i][column] = 1;
		}
	}

	render();
}

void ArduinoLEDBoard::setColumnsValue(const float* values, size_t count, float minValue, float maxValue) {
	clear();

	if (values == nullptr) {
		return;
	}

	const size_t limit = count < kWidth ? count : kWidth;
	for (size_t column = 0; column < limit; ++column) {
		setColumnValue(static_cast<uint8_t>(column), values[column], minValue, maxValue);
	}
}

void ArduinoLEDBoard::setCell(uint8_t column, uint8_t row, bool on) {
	canvas[row][column] = on ? 1 : 0;
}

void ArduinoLEDBoard::render() {
	uint32_t frame[3] = {0, 0, 0};
	ArduinoLEDMatrix::loadPixelsToBuffer(&canvas[0][0], sizeof(canvas), frame);
	matrix.loadFrame(frame);
}

uint8_t ArduinoLEDBoard::clampPercent(int value) {
	if (value < 0) {
		return 0;
	}

	if (value > 100) {
		return 100;
	}

	return static_cast<uint8_t>(value);
}
