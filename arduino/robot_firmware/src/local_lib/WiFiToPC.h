#ifndef WIFI_TO_PC_H
#define WIFI_TO_PC_H

#include <Arduino.h>
#include <WiFiS3.h>   // Replaces <WiFi.h> + <WiFiUdp.h> for UNO R4 WiFi (ESP32-S3-MINI module)

class WiFiToPC {
    public:
        WiFiToPC(String ssid, String password, unsigned int in_port, unsigned int out_port);
        void begin();
        String getLocalIP() const;
        bool receiveData(float& velocity, float& velocityAngle, bool& zeroRequested);
        void sendData(float x, float y, float time_stamp);

    private:
        WiFiUDP udp;
        String ssid;
        String password;
        const unsigned int inPort; // Local port to listen on
        const unsigned int outPort; // Local port to send from
        IPAddress clientIP;
        uint16_t clientPort = 0;
        bool hasClient = false;
        unsigned long lastTelemetrySendMs = 0;
        const unsigned long telemetrySendIntervalMs = 20;
};

#endif