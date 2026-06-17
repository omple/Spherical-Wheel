// Configuration file for the Spherical Wheel Robot

// Robot physical parameters
#define WHEEL_RADIUS 0.03f  // meters
#define MAX_RPM 29.0f // maximum revolutions per minute for the Dynamixel motors
#define MAX_SPEED_MPS (2.0f * 3.14159f * WHEEL_RADIUS * (MAX_RPM / 60.0f)) // maximum speed in meters per second

// Serial communication parameters
#define SERIAL_BAUD_RATE 115200

// Dynamixel motor configuration
#define DYNAMIXEL_BAUD_RATE 57600
#define DYNAMIXEL_PROTOCOL_VERSION 2.0f
#define DYNAMIXEL_RX_PIN 26 // GPIO pin for RX
#define DYNAMIXEL_TX_PIN 0 // GPIO pin for TX 
#define DXL_SERIAL Serial2

// Bluetooth configuration
#define BLUETOOTH_DEVICE_NAME "BT_Spherical_Wheel"