#include <Arduino.h>
#include <WiFiS3.h>      // Replaces <WiFi.h> + <WiFiUdp.h> used on the M5StickCPlus (ESP32).
#include "WiFiToPC.h"

/// @brief Constructor for WiFiToPC class
/// @param ssid
/// @param password
/// @param in_port
/// @param out_port
WiFiToPC::WiFiToPC(String ssid, String password, unsigned int in_port, unsigned int out_port)
    : ssid(ssid), password(password), inPort(in_port), outPort(out_port) {
    // Constructor implementation
}

void WiFiToPC::begin() {
    // On UNO R4 WiFi, WPA2 access points require a password of at least 8 characters.
    // If a shorter/empty password is supplied, fall back to an open network instead
    // of calling beginAP() with an invalid password (which can fail to start correctly).
    int apStatus;
    if (password.length() >= 8) {
        apStatus = WiFi.beginAP(ssid.c_str(), password.c_str());
    } else {
        apStatus = WiFi.beginAP(ssid.c_str());
    }

    if (apStatus != WL_AP_LISTENING) {
        Serial.println("WiFiToPC: failed to start access point");
    }

    udp.begin(inPort);
    hasClient = false;
    lastTelemetrySendMs = 0;
}

String WiFiToPC::getLocalIP() const {
    return WiFi.localIP().toString();
}

bool WiFiToPC::receiveData(float& velocity, float& velocityAngle, bool& zeroRequested) {
    zeroRequested = false;
    bool receivedCommand = false;

    // UNO R4 WiFi has only ~32KB of SRAM (vs ~520KB on the M5StickCPlus's ESP32),
    // so a fixed, bounded buffer is used instead of a variable-length array sized
    // directly off the incoming packet size.
    const int kMaxPacketLen = 64;

    while (udp.parsePacket() > 0) {
        clientIP = udp.remoteIP();
        hasClient = true;

        char incomingPacket[kMaxPacketLen + 1];
        int packetSize = udp.available();
        int readLen = (packetSize < kMaxPacketLen) ? packetSize : kMaxPacketLen;
        int len = udp.read(incomingPacket, readLen);
        if (len <= 0) {
            continue;
        }

        incomingPacket[len] = '\0';
        String dataStr(incomingPacket);
        dataStr.trim();

        if (dataStr.equalsIgnoreCase("ZERO")) {
            zeroRequested = true;
            receivedCommand = true;
            continue;
        }

        int commaIndex = dataStr.indexOf(',');
        if (commaIndex > 0 && commaIndex < dataStr.length() - 1) {
            float candidateVelocity = dataStr.substring(0, commaIndex).toFloat();
            float candidateAngle = dataStr.substring(commaIndex + 1).toFloat();

            if (!isnan(candidateVelocity) && !isnan(candidateAngle)) {
                velocity = candidateVelocity;
                velocityAngle = candidateAngle;
                receivedCommand = true;
            }
        }
    }

    return receivedCommand;
}

void WiFiToPC::sendData(float x, float y, float time_stamp) {
    if (!hasClient) {
        return;
    }

    unsigned long now = millis();
    if (now - lastTelemetrySendMs < telemetrySendIntervalMs) {
        return;
    }

    String dataStr = String(x) + "," + String(y) + "," + String(time_stamp);
    // Commands can originate from an ephemeral socket on the PC.  Telemetry must
    // still go to the configured PC receive port; replying to clientPort sends it
    // to the command socket, while the Python receiver listens on outPort.
    udp.beginPacket(clientIP, outPort);
    udp.write((const uint8_t*)dataStr.c_str(), dataStr.length());
    udp.endPacket();
    lastTelemetrySendMs = now;
}
