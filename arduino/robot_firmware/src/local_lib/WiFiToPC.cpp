#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include "WiFiToPC.h"

/// @brief Constructor for WiFiToPC class
/// @param ssid 
/// @param password 
/// @param in_port 
/// @param out_port 
WiFiToPC::WiFiToPC(String ssid, String password, unsigned int in_port, unsigned int out_port) : ssid(ssid), password(password), inPort(in_port), outPort(out_port) {
    // Constructor implementation
}

void WiFiToPC::begin() {
    WiFi.mode(WIFI_AP);
    WiFi.softAP(ssid, password);
    WiFi.setSleep(false);
    udp.begin(inPort);
}

String WiFiToPC::getLocalIP() const {
    return WiFi.softAPIP().toString();
}

bool WiFiToPC::receiveData(float& velocity, float& velocityAngle, bool& zeroRequested) {
    zeroRequested = false;
    int packetSize = udp.parsePacket();
    if (packetSize) {
        char incomingPacket[packetSize + 1];
        int len = udp.read(incomingPacket, packetSize);
        if (len > 0) {
            incomingPacket[len] = '\0';
            String dataStr(incomingPacket);
            dataStr.trim();

            if (dataStr == "ZERO") {
                zeroRequested = true;
                return false;
            }

            int commaIndex = dataStr.indexOf(',');
            if (commaIndex > 0) {
                velocity = dataStr.substring(0, commaIndex).toFloat();
                velocityAngle = dataStr.substring(commaIndex + 1).toFloat();
                return true;
            }
        }
    }
    return false;
}

void WiFiToPC::sendData(float x, float y, float time_stamp) {
    String dataStr = String(x) + "," + String(y) + "," + String(time_stamp);
    udp.beginPacket(udp.remoteIP(), outPort);
    udp.write((const uint8_t*)dataStr.c_str(), dataStr.length());
    udp.endPacket();
}

