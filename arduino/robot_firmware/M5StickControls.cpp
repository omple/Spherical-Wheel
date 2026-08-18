#if 0  // Legacy M5Stick/ESP32 implementation; excluded from the UNO R4 WiFi sketch.
#include "esp32-hal.h"
#include "M5StickControls.h"

int lastTime = 0;
int updateTime = 0;
int lastScreenTime = 0;
int screenUpdateTime = 0;
/// @brief Constructor for the M5StickControls class.
M5StickControls::M5StickControls(const int updateMillis, const int screenMillis) {
    updateTime = updateMillis;
    screenUpdateTime = screenMillis;
}

/// @brief Initializes the M5StickCPlus device.
void M5StickControls::init() {
    M5.begin();
    M5.Lcd.setRotation(3);
    M5.Lcd.fillScreen(BLACK);
    M5.Lcd.setCursor(0, 0, 2);
    
    lastTime = millis();
    lastScreenTime = millis();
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

// #Z - text on screen of M5

/// @brief Prints text to the screen.
/// @param text The text to print on the screen.
/// @return true if the text was printed successfully, false otherwise.
bool M5StickControls::printScreen(const String& text) {
    M5.Lcd.println(text);
    return true;
}

// #Z - counter, based on loop time not the time 

/// @brief Prints text to the screen with a loop count.
/// @return true if the text was printed successfully, false otherwise.
bool M5StickControls::loopCounter() {
    if(millis() - lastTime > updateTime){
      lastTime = millis();
      return true;
    }
    return false;
}

bool M5StickControls::screenLoopCounter(){
    if(millis() - lastScreenTime > screenUpdateTime){
      lastScreenTime = millis();
      return true;
    }
    return false;
}
#endif
