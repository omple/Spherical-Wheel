from math import atan2
import time

try:
    from ..WheelKinematicEstimator import estimate_m1_m2_m3_rpm
except ImportError:
    from WheelKinematicEstimator import estimate_m1_m2_m3_rpm


def robot_loop(curr_state):
    host_time_base_ms = None
    esp_time_base_ms = None
    target_period_seconds = 1/ 100
    next_tick_time = time.perf_counter()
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
                if host_time_base_ms is None:
                    host_time_base_ms = time.perf_counter() * 1000.0

                # poll controller
                if curr_state.controller is not None:
                    left_stick_x, left_stick_y = curr_state.controller.get_left_stick()
                    motor1_rpm, motor2_rpm, motor3_rpm = estimate_m1_m2_m3_rpm(left_stick_x, left_stick_y, 0.0, 29.0)
                else:
                    left_stick_x, left_stick_y = 0.0, 0.0
                    motor1_rpm, motor2_rpm, motor3_rpm = 0.0, 0.0, 0.0
                # store controller info
                with curr_state.lock:
                    state.controller_left_stick_x = left_stick_x if left_stick_x is not None else 0.0
                    state.controller_left_stick_y = left_stick_y if left_stick_y is not None else 0.0
                    state.motor1_RPM = motor1_rpm
                    state.motor2_RPM = motor2_rpm
                    state.motor3_RPM = motor3_rpm

                # calculate velocity and send to controller
                if left_stick_x is not None and left_stick_y is not None:
                    velocity = (left_stick_x**2 + left_stick_y**2) ** 0.5
                    angle = atan2(left_stick_y, left_stick_x)

                    if curr_state.robot_is_real:
                        curr_state.wifi_esp32.send_data(round(velocity,4), round(angle,6))
                # read data from sensor
                if curr_state.robot_is_real:
                    x_ode, y_ode, time_stamp = curr_state.wifi_esp32.receive_data()
                else:
                    x_ode, y_ode, time_stamp = 0.0, 0.0, 0.0

                if esp_time_base_ms is None and time_stamp is not None:
                    esp_time_base_ms = time_stamp

                host_elapsed_ms = (
                    time.perf_counter() * 1000.0 - host_time_base_ms
                    if host_time_base_ms is not None
                    else 0.0
                )
                esp_elapsed_ms = (
                    time_stamp - esp_time_base_ms
                    if time_stamp is not None and esp_time_base_ms is not None
                    else 0.0
                )

                with curr_state.lock:
                    if x_ode is not None and y_ode is not None:
                        x_ode = x_ode / 10000 * 24.2 * 0.1521 * 0.39216 *(20/14.05)
                        y_ode = y_ode / 10000 * 24.2 * 0.1521 * 0.39216 *(20/14.05)
                        state.telemetry_raw_x = x_ode
                        state.telemetry_raw_y = y_ode
                        x_relative = x_ode - state.telemetry_zero_offset_x
                        y_relative = y_ode - state.telemetry_zero_offset_y
                        state.telemetry_x = x_relative
                        state.telemetry_y = y_relative
                        state.telemetry_time_stamp = esp_elapsed_ms
                        state.telemetry_path_x.append(x_relative)
                        state.telemetry_path_y.append(y_relative)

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
                        'time_stamp' : host_elapsed_ms,
                        'time_stamp_esp': esp_elapsed_ms,
                        'camera_x_pos': state.camera_x_cm,
                        'camera_y_pos': state.camera_y_cm,
                        'sensor_x_pos': state.telemetry_x,
                        'sensor_y_pos': state.telemetry_y,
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
                    state.motor1_RPM = 0.0
                    state.motor2_RPM = 0.0
                    state.motor3_RPM = 0.0

            else:
                with curr_state.lock:
                    state.status = "Not connected"
                    state.controller_left_stick_x = 0.0
                    state.controller_left_stick_y = 0.0
                    state.motor1_RPM = 0.0
                    state.motor2_RPM = 0.0
                    state.motor3_RPM = 0.0

            next_tick_time += target_period_seconds
            sleep_time = next_tick_time - time.perf_counter()
            if sleep_time > 0:
                time.sleep(sleep_time)
            else:
                # We overran the budget, so resync instead of accumulating drift.
                next_tick_time = time.perf_counter()

    finally:
        if curr_state.cap is not None:
            curr_state.cap.release()
        if curr_state.data_output is not None:
            curr_state.data_output.close()
