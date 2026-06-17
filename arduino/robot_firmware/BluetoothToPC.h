#include "BluetoothSerial.h"

class BluetoothToPC {
    public:
        BluetoothToPC();
        bool begin(String deviceName);
        bool isConnected();
        void sendOdometryData(float x, float y);
        void receiveVelocityData(float& velocity, float& velocityAngle);

    private:
        BluetoothSerial btSerial;
};