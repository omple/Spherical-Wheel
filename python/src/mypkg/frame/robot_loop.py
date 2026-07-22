from math import atan2
import time


def robot_loop(curr_state):
    try:
        while True:
            with curr_state.lock:
                if curr_state.gui_finished:
                    if curr_state.data_output is not None:
                        curr_state.data_output.close()
                    if curr_state.cap is not None:
                        curr_state.cap.release()
                    break
                state = curr_state.state
                connected = state.connected
                enabled = state.enabled

            if connected and enabled:
                # poll controller
                if curr_state.controller is not None:
                    left_stick_x, left_stick_y = curr_state.controller.get_left_stick()
                else:
                    left_stick_x, left_stick_y = 0.0, 0.0
                # store controller info
                with curr_state.lock:
                    state.controller_left_stick_x = left_stick_x if left_stick_x is not None else 0.0
                    state.controller_left_stick_y = left_stick_y if left_stick_y is not None else 0.0
                # calculate velocity and send to controller
                if left_stick_x is not None and left_stick_y is not None:
                    velocity = (left_stick_x**2 + left_stick_y**2) ** 0.5
                    angle = atan2(left_stick_y, left_stick_x)
                
                    if curr_state.robot_is_real:
                        curr_state.wifi_esp32.send_data(velocity, angle)
                # read data from sensor
                if curr_state.robot_is_real:
                    x_ode, y_ode, time_stamp = curr_state.wifi_esp32.receive_data()
                else:
                    x_ode, y_ode, time_stamp = 0.0, 0.0, 0.0

                with curr_state.lock:
                    if x_ode is not None and y_ode is not None:
                        x_ode = x_ode / 10000
                        y_ode = y_ode / 10000
                        state.telemetry_x = x_ode
                        state.telemetry_y = y_ode
                        state.telemetry_time_stamp = time_stamp
                        state.telemetry_path_x.append(x_ode)
                        state.telemetry_path_y.append(y_ode)

                        if len(state.telemetry_path_x) > 500:
                            state.telemetry_path_x.pop(0)
                            state.telemetry_path_y.pop(0)

                        state.status = "Receiving telemetry"
                if curr_state.camera_is_real and curr_state.camera is not None:
                    if curr_state.cap is None or not curr_state.cap.isOpened():
                        curr_state.cap = curr_state.camera.start_camera()

                    frame = curr_state.camera.read_frame(curr_state.cap)
                    data = curr_state.camera.process_frame(frame)

                    with curr_state.lock:
                        state.last_camera_data = str(data) if data else "No camera data"
                        state.camera_x_cm = data["x_from_center_cm"] if data else 0.0
                        state.camera_y_cm = data["y_from_center_cm"] if data else 0.0

                    curr_state.data_output.write_data({
                        'time_stamp' : time.time(),
                        'time_stamp_esp': time_stamp,
                        'camera_x_pos': state.camera_x_cm,
                        'camera_y_pos': state.camera_y_cm,
                        'sensor_x_pos': x_ode,
                        'sensor_y_pos': y_ode,
                        'joy_x_pos': state.controller_left_stick_x,
                        'joy_y_pos': state.controller_left_stick_y,
                        'motor1_RPM': state.motor1_RPM,
                        'motor2_RPM': state.motor2_RPM,
                        'motor3_RPM': state.motor3_RPM
                    })

            elif connected and not enabled:
                with curr_state.lock:
                    state.status = "Connected but disabled"
                    state.controller_left_stick_x = 0.0
                    state.controller_left_stick_y = 0.0

            else:
                with curr_state.lock:
                    state.status = "Not connected"
                    state.controller_left_stick_x = 0.0
                    state.controller_left_stick_y = 0.0

            time.sleep(0.005)

    finally:
        if curr_state.cap is not None:
            curr_state.cap.release()
        if curr_state.data_output is not None:
            curr_state.data_output.close()
