#include "WheelKinematics.h"
#include <Arduino.h>
#include <cmath>
#include "src/local_lib/DynamixelMotor.h"

#define PI 3.14159265358979323846

/// @brief Constructor for the WheelKinematics class, initializes wheel radius and maximum RPM, and sets initial velocities to zero.
/// @param wheelRadius 
/// @param MAX_RPM 
/// @param motor1 Reference to the first dynamixel motor
/// @param motor2 Reference to the second dynamixel motor
/// @param motor3 Reference to the third dynamixel motor
WheelKinematics::WheelKinematics(float wheelRadius, float MAX_RPM, DynamixelMotor& motor1, DynamixelMotor& motor2, DynamixelMotor& motor3)
    : wheelRadius(wheelRadius), MAX_RPM(MAX_RPM), linearVelocity(0.0f), velocityAngle(0.0f), wheelOneSpeed(0.0f), wheelTwoSpeed(0.0f), wheelThreeSpeed(0.0f), motor1(motor1), motor2(motor2), motor3(motor3) {
}

/// @brief Gets the speeds of the three wheels.
/// @param wheelOne velocity in RPM for wheel one
/// @param wheelTwo velocity in RPM for wheel two
/// @param wheelThree velocity in RPM for wheel three
void WheelKinematics::getWheelSpeeds(float& wheelOne, float& wheelTwo, float& wheelThree) const {
    wheelOne = this->wheelOneSpeed;
    wheelTwo = this->wheelTwoSpeed;
    wheelThree = this->wheelThreeSpeed;
}

/// @brief Sets the robot's linear velocity and angle, and calculates the corresponding wheel speeds based on the desired velocity and angle.
/// @param linearVelocity the desired linear velocity of the robot in meters per second
/// @param velocityAngle the desired angle of the robot's velocity in radians
void WheelKinematics::setRobotVelocity(float linearVelocity, float velocityAngle) {
    this->linearVelocity = linearVelocity;
    this->velocityAngle = velocityAngle;

    float angle = velocityAngle / PI * 180;

    float M1 = 0, M2 = 0,M3 = 0;
    if(abs(linearVelocity) > 0.1){
      if((angle < 180 && angle > 90) || (angle > -180 && angle < -150)){
        if(pastState != 1){
            pastState = 1;
            motor2.stop();
            motor1.setTorque(true);
            motor2.setTorque(false);
            motor3.setTorque(true);
        }
        M1 = linearVelocity * sin(velocityAngle) - linearVelocity * cos(velocityAngle) * tan(PI/6);
        M3 = linearVelocity * cos(velocityAngle) / cos(PI/6);
      }else if (angle < -30 && angle > -150){
        if(pastState != 2){
            pastState = 2;
            motor1.stop();
            motor1.setTorque(false);
            motor2.setTorque(true);
            motor3.setTorque(true);
        }
        M2 = (linearVelocity * sin(velocityAngle)- linearVelocity * cos(velocityAngle) * tan(PI/6)) / (sin(-1*PI/6) - cos(-1*PI/6) * tan(PI/6));
        M3 = ( linearVelocity *sin(velocityAngle)- linearVelocity * cos(velocityAngle) * tan(-1*PI/6)) / (sin(PI/6) - cos(PI/6) * tan(-1*PI/6));
      }else{
        if(pastState != 3){
            pastState = 3;
            motor3.stop();
            motor1.setTorque(true);
            motor2.setTorque(true);
            motor3.setTorque(false);
        }
        M1 = linearVelocity * sin(velocityAngle) - linearVelocity * cos(velocityAngle) * tan(-1*PI/6);
        M2 = linearVelocity * cos(velocityAngle) / cos(-1*PI/6);
      }

      //#Z- if it was in center put all motor to zero.
    }else{
        pastState = 0;
        motor1.stop();
        motor2.stop();
        motor3.stop();
        motor1.setTorque(false);
        motor2.setTorque(false);
        motor3.setTorque(false);
        return;
    }

    // #Z - just checking the calculated speed does not exceed the max posssible rpm of dynamixel

    this->wheelOneSpeed = fabs(bindWheelSpeedsToVelocity(M1 * MAX_RPM * 0.8, MAX_RPM));
    this->wheelTwoSpeed = fabs(bindWheelSpeedsToVelocity(M2 * MAX_RPM * 0.8, MAX_RPM));
    this->wheelThreeSpeed = fabs(bindWheelSpeedsToVelocity(M3 * MAX_RPM * 0.8, MAX_RPM));

    motor1.setVelocityRPM(this->wheelOneSpeed);
    motor2.setVelocityRPM(this->wheelTwoSpeed);
    motor3.setVelocityRPM(this->wheelThreeSpeed);
}

/// @brief Gets the robot's linear velocity and angle.
/// @param linearVelocity the current linear velocity of the robot in meters per second
/// @param velocityAngle the current angle of the robot's velocity in radians
void WheelKinematics::getRobotVelocity(float& linearVelocity, float& velocityAngle) const {
    linearVelocity = this->linearVelocity;
    velocityAngle = this->velocityAngle;
}

/// @brief Binds the wheel speeds to the maximum velocity.
/// @param velocity the current velocity of the wheel
/// @param maxVelocity the maximum velocity that the wheel can physically achieve
/// @return the bounded velocity
float WheelKinematics::bindWheelSpeedsToVelocity(float velocity, float maxVelocity) {
    if (velocity > maxVelocity) {
        velocity = maxVelocity;
    } else if (velocity < -maxVelocity) {
        velocity = -maxVelocity;
    }
    return velocity;
}