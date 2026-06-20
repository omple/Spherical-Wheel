class WheelKinematics {
    public:
        WheelKinematics(float wheelRadius, float MAX_RPM);
        void setWheelSpeeds(float wheelOneSpeed, float wheelTwoSpeed, float wheelThreeSpeed);
        void getWheelSpeeds(float& wheelOneSpeed, float& wheelTwoSpeed, float& wheelThreeSpeed) const;
        void setRobotVelocity(float linearVelocity, float velocityAngle);
        void getRobotVelocity(float& linearVelocity, float& velocityAngle) const;
        float bindWheelSpeedsToVelocity(float velocity, float maxVelocity);

    private:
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
};