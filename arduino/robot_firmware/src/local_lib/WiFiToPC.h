#ifndef WIFI_TO_PC_H
#define WIFI_TO_PC_H

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>

class WiFiToPC {
    public:
        WiFiToPC(String ssid, String password, unsigned int port);
        void begin();
        String getLocalIP() const;
        bool receiveData(float& velocity, float& velocityAngle);
        void sendData(float x, float y);

    private:
        WiFiUDP udp;
        String ssid;
        String password;
        const unsigned int localPort; // Local port to listen on
};

#endif