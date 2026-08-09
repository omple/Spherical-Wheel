from dataclasses import dataclass, field


@dataclass
class RobotState:
    connected: bool = False
    enabled: bool = False
    robot_data_source: str = "Simulated"
    camera_data_source: str = "Simulated"
    system_data_source: str = "Robot: Simulated | Camera: Simulated"
    telemetry_x: float = 0.0
    telemetry_y: float = 0.0
    telemetry_time_stamp: float = 0.0
    camera_x_cm: float = 0.0
    camera_y_cm: float = 0.0
    controller_left_stick_x: float = 0.0
    controller_left_stick_y: float = 0.0
    status: str = "Idle"
    last_camera_data: str = "None"
    telemetry_raw_x: float = 0.0
    telemetry_raw_y: float = 0.0
    telemetry_zero_offset_x: float = 0.0
    telemetry_zero_offset_y: float = 0.0
    telemetry_path_x: list[float] = field(default_factory=lambda: [0.0])
    telemetry_path_y: list[float] = field(default_factory=lambda: [0.0])
    motor1_RPM: float = 0.0
    motor2_RPM: float = 0.0
    motor3_RPM: float = 0.0

    def configure_sources(self, robot_is_real: bool, camera_is_real: bool):
        self.robot_data_source = "Real Hardware" if robot_is_real else "Simulated"
        self.camera_data_source = "Real Hardware" if camera_is_real else "Simulated"

        if robot_is_real and camera_is_real:
            self.system_data_source = "Robot: Real | Camera: Real"
        elif robot_is_real and not camera_is_real:
            self.system_data_source = "Robot: Real | Camera: Simulated"
        elif not robot_is_real and camera_is_real:
            self.system_data_source = "Robot: Simulated | Camera: Real"
        else:
            self.system_data_source = "Robot: Simulated | Camera: Simulated"
