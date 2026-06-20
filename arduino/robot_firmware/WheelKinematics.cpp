#include "WheelKinematics.h"
#include <cmath>

#define PI 3.14159265358979323846

/// @brief Constructor for the WheelKinematics class, initializes wheel radius and maximum RPM, and sets initial velocities to zero.
/// @param wheelRadius 
/// @param MAX_RPM 
WheelKinematics::WheelKinematics(float wheelRadius, float MAX_RPM)
    : wheelRadius(wheelRadius), MAX_RPM(MAX_RPM), linearVelocity(0.0f), velocityAngle(0.0f), wheelOneSpeed(0.0f), wheelTwoSpeed(0.0f), wheelThreeSpeed(0.0f) {
}

/// @brief Sets the speeds of the three wheels and calculates the robot's linear velocity and angle based on these speeds.
/// @param wheelOneSpeed velocity in RPM for wheel one
/// @param wheelTwoSpeed velocity in RPM for wheel two
/// @param wheelThreeSpeed velocity in RPM for wheel three
void WheelKinematics::setWheelSpeeds(float wheelOneSpeed, float wheelTwoSpeed, float wheelThreeSpeed) {
    this->wheelOneSpeed = wheelOneSpeed;
    this->wheelTwoSpeed = wheelTwoSpeed;
    this->wheelThreeSpeed = wheelThreeSpeed;

    float vx = (wheelOneSpeed * cos(PI/2) - wheelTwoSpeed * cos(-3*PI/4) - wheelThreeSpeed * cos(-PI/4));
    float vy = (wheelThreeSpeed * sin(-PI/4) - wheelTwoSpeed * sin(-3*PI/4));
    
    this->linearVelocity = sqrt(vx * vx + vy * vy);
    this->velocityAngle = atan2(vy, vx);
}


/// @brief Gets the speeds of the three wheels.
/// @param wheelOneSpeed velocity in RPM for wheel one
/// @param wheelTwoSpeed velocity in RPM for wheel two
/// @param wheelThreeSpeed velocity in RPM for wheel three
void WheelKinematics::getWheelSpeeds(float& wheelOneSpeed, float& wheelTwoSpeed, float& wheelThreeSpeed) const {
    wheelOneSpeed = this->wheelOneSpeed;
    wheelTwoSpeed = this->wheelTwoSpeed;
    wheelThreeSpeed = this->wheelThreeSpeed;
}

/// @brief Sets the robot's linear velocity and angle, and calculates the corresponding wheel speeds based on the desired velocity and angle.
/// @param linearVelocity the desired linear velocity of the robot in meters per second
/// @param velocityAngle the desired angle of the robot's velocity in radians
void WheelKinematics::setRobotVelocity(float linearVelocity, float velocityAngle) {
    this->linearVelocity = linearVelocity;
    this->velocityAngle = velocityAngle;

    float angle = velocityAngle / PI * 180;

    float M1 = 0, M2 = 0,M3 = 0;
    if(abs(linearVelocity) > 50){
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

    this->wheelOneSpeed = abs(bindWheelSpeedsToVelocity(M1, MAX_RPM));
    this->wheelTwoSpeed = abs(bindWheelSpeedsToVelocity(M2, MAX_RPM));
    this->wheelThreeSpeed = abs(bindWheelSpeedsToVelocity(M3, MAX_RPM));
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