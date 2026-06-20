#include "WheelKinematics.h"
#include <Arduino.h>
#include <cmath>

#define PI 3.14159265358979323846

/// @brief Constructor for the WheelKinematics class, initializes wheel radius and maximum RPM, and sets initial velocities to zero.
/// @param wheelRadius 
/// @param MAX_RPM 
WheelKinematics::WheelKinematics(float wheelRadius, float MAX_RPM)
    : wheelRadius(wheelRadius), MAX_RPM(MAX_RPM), linearVelocity(0.0f), velocityAngle(0.0f), wheelOneSpeed(0.0f), wheelTwoSpeed(0.0f), wheelThreeSpeed(0.0f) {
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
      if((angle < 180 && angle > 90) || (angle > -180 && angle < -135)){
        M1 = linearVelocity * sin(velocityAngle) - linearVelocity * cos(velocityAngle) * tan(-7*PI/4);
        M3 = linearVelocity * cos(velocityAngle) / cos(-7*PI/4);
      }else if (angle < -45 && angle > -135){
        M2 = (linearVelocity * sin(velocityAngle)- linearVelocity * cos(velocityAngle) * tan(-7*PI/4)) / (sin(-1*PI/4) - cos(-1*PI/4) * tan(-7*PI/4));
        M3 = ( linearVelocity *sin(velocityAngle)- linearVelocity * cos(velocityAngle) * tan(-1*PI/4)) / (sin(-7*PI/4) - cos(-7*PI/4) * tan(-1*PI/4));
      }else{
        M1 = linearVelocity * sin(velocityAngle) - linearVelocity * cos(velocityAngle) * tan(-1*PI/4);
        M2 = linearVelocity * cos(velocityAngle) / cos(-1*PI/4);
      }
    }

    this->wheelOneSpeed = fabs(bindWheelSpeedsToVelocity(M1 * MAX_RPM * 0.7, MAX_RPM));
    this->wheelTwoSpeed = fabs(bindWheelSpeedsToVelocity(M2 * MAX_RPM * 0.7, MAX_RPM));
    this->wheelThreeSpeed = fabs(bindWheelSpeedsToVelocity(M3 * MAX_RPM * 0.7, MAX_RPM));

    Serial.print("linearVelocity: ");
    Serial.println(linearVelocity);

    Serial.print("M1: ");
    Serial.println(M1);
    Serial.print("M2: ");
    Serial.println(M2);
    Serial.print("M3: ");
    Serial.println(M3);

    Serial.print("wheelOneSpeed: ");
    Serial.println(this->wheelOneSpeed);
    Serial.print("wheelTwoSpeed: ");
    Serial.println(this->wheelTwoSpeed);
    Serial.print("wheelThreeSpeed: ");
    Serial.println(this->wheelThreeSpeed);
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