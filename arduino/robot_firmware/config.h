// Configuration file for the Spherical Wheel Robot

// Robot physical parameters
#define WHEEL_RADIUS 0.03f  // meters
#define MAX_RPM 29.0f // maximum revolutions per minute for the Dynamixel motors
#define MAX_SPEED_MPS (2.0f * 3.14159f * WHEEL_RADIUS * (MAX_RPM / 60.0f)) // maximum speed in meters per second

// Flow sensor configuration
#define FLOW_SERIAL flowSerial // SoftwareSerial instance for the optical flow sensor
#define FLOW_SENSOR_RX 2 // GPIO pin for SoftwareSerial RX
#define FLOW_SENSOR_TX 3 // GPIO pin for SoftwareSerial TX
#define FLOW_BAUD_RATE 19200 // Baud rate for optical flow sensor

// Serial communication parameters
#define SERIAL_BAUD_RATE 115200

// Dynamixel motor configuration
#define DYNAMIXEL_BAUD_RATE 57600
#define DYNAMIXEL_PROTOCOL_VERSION 2.0f
#define DYNAMIXEL_RX_PIN 0 // GPIO pin for RX
#define DYNAMIXEL_TX_PIN 1 // GPIO pin for TX 
#define DXL_SERIAL Serial1

// Bluetooth configuration
#define BLUETOOTH_DEVICE_NAME "BT_Spherical_Wheel"

// Wifi configuration
#define WIFI_SSID "ESP32-Spherical-Wheel"
#define WIFI_PASSWORD "123456789"
#define UDP_IN_PORT 49998
#define UDP_OUT_PORT 49999