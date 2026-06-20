#include <Arduino.h>
#include "BluetoothToPC.h"
#include "BluetoothSerial.h"
#include "config.h"

BluetoothToPC::BluetoothToPC() {
}

/// @brief Initializes the Bluetooth connection with the specified device name.
/// @param deviceName The name of the Bluetooth device to connect to.
/// @return True if the connection is successful, false otherwise.
bool BluetoothToPC::begin(String deviceName, BluetoothSerial& SerialBT) {
    btSerial.setTimeout(50);
    btSerial = SerialBT;
    return btSerial.begin(deviceName);
}

/// @brief Checks if the Bluetooth connection is established.
/// @return True if connected, false otherwise.
bool BluetoothToPC::isConnected() {
    return btSerial.connected();
}

/// @brief Sends odometry data via Bluetooth.
/// @param x The x-coordinate of the robot's position.
/// @param y The y-coordinate of the robot's position.
void BluetoothToPC::sendOdometryData(float x, float y) {
    if (isConnected()) {
        String data = String(x) + "," + String(y);
        btSerial.println(data);
    }
}

/// @brief Receives velocity data via Bluetooth.
/// Also handles handshake messages from the PC.
/// @param velocity The received linear velocity in meters per second.
/// @param velocityAngle The received angular velocity in radians per second.
void BluetoothToPC::receiveVelocityData(float& velocity, float& velocityAngle) {
    if (!isConnected() || !btSerial.available()) {
        return;
    }

    String data = btSerial.readStringUntil('\n');
    data.trim();

    if (data.length() == 0) {
        return;
    }

    // Handshake support for Python connect()
    if (data == "PING") {
        btSerial.println("ACK");
        return;
    }

    int commaIndex = data.indexOf(',');
    if (commaIndex < 0) {
        return;
    }

    velocity = data.substring(0, commaIndex).toFloat();
    velocityAngle = data.substring(commaIndex + 1).toFloat();
}