#include "M5StickControls.h"

int loopPrintCnt = 0;
int PRINTCNTMAX = 10;
/// @brief Constructor for the M5StickControls class.
M5StickControls::M5StickControls() {
}

/// @brief Initializes the M5StickCPlus device.
void M5StickControls::init() {
    M5.begin();
    M5.Lcd.setRotation(3);
    M5.Lcd.fillScreen(BLACK);
    M5.Lcd.setCursor(0, 0, 2);
}

/// @brief Checks if Button A is pressed.
/// @return true if Button A is pressed, false otherwise.
bool M5StickControls::isButtonAPressed() {
    return M5.BtnA.isPressed();
}

/// @brief Checks if Button B is pressed.
/// @return true if Button B is pressed, false otherwise.
bool M5StickControls::isButtonBPressed() {
    return M5.BtnB.isPressed();
}

/// @brief Clears the screen.
/// @return true if the screen was cleared successfully, false otherwise.
bool M5StickControls::clearScreen() {
    M5.Lcd.fillScreen(BLACK);
    M5.Lcd.setCursor(0, 0, 2);
    return true;
}

/// @brief Prints text to the screen.
/// @param text The text to print on the screen.
/// @return true if the text was printed successfully, false otherwise.
bool M5StickControls::printScreen(const String& text) {
    M5.Lcd.println(text);
    return true;
}

/// @brief Prints text to the screen with a loop count.
/// @return true if the text was printed successfully, false otherwise.
bool M5StickControls::loopCounter() {
    if(loopPrintCnt > PRINTCNTMAX){
      loopPrintCnt = 0;
      return true;
    }
    loopPrintCnt++;
    return false;
}
