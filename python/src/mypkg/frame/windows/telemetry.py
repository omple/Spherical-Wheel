import dearpygui.dearpygui as dpg


def initialize_telemetry_window(display):
    display.state.telemetry_x = 0.0
    display.state.telemetry_y = 0.0
    display.state.status = "Idle"
    display.state.telemetry_raw_x = 0.0
    display.state.telemetry_raw_y = 0.0
    display.state.telemetry_zero_offset_x = 0.0
    display.state.telemetry_zero_offset_y = 0.0
    display.state.telemetry_path_x = [display.state.telemetry_x]
    display.state.telemetry_path_y = [display.state.telemetry_y]


def build_telemetry_window(display):
    with dpg.window(label="Telemetry", pos=(20, 320), width=300, height=360):
        dpg.add_text(
            f"Telemetry: x={display.state.telemetry_x:.2f} cm, y={display.state.telemetry_y:.2f} cm, Time: {display.state.telemetry_time_stamp:.2f} ms",
            tag="telemetry_text",
        )
        dpg.add_text(f"Status: {display.state.status}", tag="status_text")
        dpg.add_text(
            f"Camera X: {display.state.camera_x_cm:.2f} cm, Camera Y: {display.state.camera_y_cm:.2f} cm",
            tag="camera_pos_text",
        )

        with dpg.plot(label="Telemetry Position (cm)", height=220, width=280):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="X (cm)", tag="telemetry_x_axis")
            dpg.add_plot_axis(dpg.mvYAxis, label="Y (cm)", tag="telemetry_y_axis")

            dpg.add_line_series(
                display.state.telemetry_path_x,
                display.state.telemetry_path_y,
                label="Path",
                parent="telemetry_y_axis",
                tag="telemetry_trail_series",
            )

            dpg.add_scatter_series(
                [display.state.telemetry_x],
                [display.state.telemetry_y],
                label="Current Position",
                parent="telemetry_y_axis",
                tag="telemetry_point_series",
            )


def configure_telemetry_window_axes():
    dpg.set_axis_limits("telemetry_x_axis", -100, 100)
    dpg.set_axis_limits("telemetry_y_axis", -100, 100)


def update_telemetry_window(display):
    with display.lock:
        telemetry_x = display.state.telemetry_x
        telemetry_y = display.state.telemetry_y
        telemetry_path_x = list(display.state.telemetry_path_x)
        telemetry_path_y = list(display.state.telemetry_path_y)
        status = display.state.status
        camera_x_cm = display.state.camera_x_cm
        camera_y_cm = display.state.camera_y_cm
        telemetry_time_stamp = display.state.telemetry_time_stamp

    dpg.set_value("telemetry_text", f"Telemetry: x={telemetry_x:.2f} cm, y={telemetry_y:.2f} cm, Time: {telemetry_time_stamp:.2f} mss")
    dpg.set_value("status_text", f"Status: {status}")
    dpg.set_value("camera_pos_text", f"Camera X: {camera_x_cm:.2f} cm, Camera Y: {camera_y_cm:.2f} cm")
    dpg.set_value("telemetry_point_series", [[telemetry_x], [telemetry_y]])
    dpg.set_value("telemetry_trail_series", [telemetry_path_x, telemetry_path_y])
