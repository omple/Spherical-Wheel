import csv
import time

class DataOutput:


    def __init__(self, filename):
        self.filename = filename
        self.file = open(self.filename, 'w', newline='')
        self.writer = csv.writer(self.file)
        self.writer.writerow(['timestamp', 'time_stamp_esp', 'camera_x_pos', 'camera_y_pos', 'sensor_x_pos', 'sensor_y_pos', 'joy_x_pos', 'joy_y_pos', 'motor1_RPM', 'motor2_RPM', 'motor3_RPM'])

    """
    Writes data to the CSV file. The data_dict should contain the following keys:
    
    Args:
        camera_x_pos (float): X position from the camera in centimeters.
        camera_y_pos (float): Y position from the camera in centimeters.
        sensor_x_pos (float): X position from the sensor in meters.
        sensor_y_pos (float): Y position from the sensor in meters.
        joy_x_pos (float): X position from the joystick.
        joy_y_pos (float): Y position from the joystick.
        motor1_RPM (float): RPM of motor 1.
        motor2_RPM (float): RPM of motor 2.
        motor3_RPM (float): RPM of motor 3.
    """
    def write_data(self, data_dict):
        self.writer.writerow([
            data_dict['time_stamp'],
            data_dict['time_stamp_esp'],
            data_dict['camera_x_pos'],
            data_dict['camera_y_pos'],
            data_dict['sensor_x_pos'],
            data_dict['sensor_y_pos'],
            data_dict['joy_x_pos'],
            data_dict['joy_y_pos'],
            data_dict['motor1_RPM'],
            data_dict['motor2_RPM'],
            data_dict['motor3_RPM']
        ])

    def close(self):
        self.file.close()