#include <Arduino.h>
#include "BluetoothToPC.h"
#include "BluetoothSerial.h"
#include "config.h"

BluetoothSerial SerialBT;
BluetoothToPC::BluetoothToPC() {
}

/// @brief Initializes the Bluetooth connection with the specified device name.
/// @param deviceName The name of the Bluetooth device to connect to.
/// @return True if the connection is successful, false otherwise.
bool BluetoothToPC::begin(String deviceName) {
    return SerialBT.begin(deviceName);
}

/// @brief Checks if the Bluetooth connection is established.
/// @return True if connected, false otherwise.
bool BluetoothToPC::isConnected(){
    return SerialBT.connected();
}

/// @brief Sends odometry data via Bluetooth.
/// @param x The x-coordinate of the robot's position.
/// @param y The y-coordinate of the robot's position.
void BluetoothToPC::sendOdometryData(float x, float y){
    if(isConnected()){
        String data = String(x) + "," + String(y);
        SerialBT.println(data);
    }
}

/// @brief Receives velocity data via Bluetooth.
/// @param velocity The received linear velocity in meters per second.
/// @param velocityAngle The received angular velocity in radians per second.
void BluetoothToPC::receiveVelocityData(float& velocity, float& velocityAngle){
    if(SerialBT.available()){
        String data = SerialBT.readString();
        int commaIndex = data.indexOf(',');
        velocity = data.substring(0, commaIndex).toFloat();
        velocityAngle = data.substring(commaIndex + 1).toFloat();
    }
}





