#ifndef WIFI_TO_PC_H
#define WIFI_TO_PC_H

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>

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
};

#endif