#include <M5StickCPlus.h>

class M5StickControls {
    public:
        M5StickControls();
        void init();
        bool isButtonAPressed();
        bool isButtonBPressed();
        bool clearScreen();
        bool printScreen(const String& text);
        bool loopCounter();
};  