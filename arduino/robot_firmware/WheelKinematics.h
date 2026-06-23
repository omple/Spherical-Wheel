#include <Arduino.h>
#include "src/local_lib/DynamixelMotor.h"


class WheelKinematics {
    public:
        WheelKinematics(float wheelRadius, float MAX_RPM, DynamixelMotor& motor1, DynamixelMotor& motor2, DynamixelMotor& motor3);
        void getWheelSpeeds(float& wheelOne, float& wheelTwo, float& wheelThree) const;
        void setRobotVelocity(float linearVelocity, float velocityAngle);
        void getRobotVelocity(float& linearVelocity, float& velocityAngle) const;
        float bindWheelSpeedsToVelocity(float velocity, float maxVelocity);

    private:

        int pastState = 0;
        // Wheel radius in meters
        float wheelRadius;

        // Robot velocity in meters per second and angle in radians
        float linearVelocity;
        float velocityAngle;

        // Wheel speeds in meters per second
        float wheelOneSpeed;
        float wheelTwoSpeed;
        float wheelThreeSpeed;
        float MAX_RPM;

        // References to the three dynamixel motors
        DynamixelMotor& motor1;
        DynamixelMotor& motor2;
        DynamixelMotor& motor3;
};