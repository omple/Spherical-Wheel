#include "BluetoothSerial.h"

class BluetoothToPC {
    public:
        BluetoothToPC();
        bool begin(String deviceName, BluetoothSerial& SerialBT);
        bool isConnected();
        void sendOdometryData(float x, float y);
        void receiveVelocityData(float& velocity, float& velocityAngle);

    private:
        BluetoothSerial btSerial;
};