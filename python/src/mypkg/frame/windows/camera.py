import dearpygui.dearpygui as dpg


def initialize_camera_window(display):
    display.state.camera_x_cm = 0.0
    display.state.camera_y_cm = 0.0
    display.state.last_camera_data = "None"


def build_camera_window(display):
    with dpg.window(label="Camera", pos=(340, 40), width=420, height=450):
        dpg.add_text("Camera feed area")
        dpg.add_text(f"Camera: {display.state.last_camera_data}", tag="camera_text")
        with dpg.plot(label="Position on XY Plane", height=340, width=400):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="X Position", tag="x_axis")
            dpg.add_plot_axis(dpg.mvYAxis, label="Y Position", tag="y_axis")
            dpg.add_scatter_series(
                [display.state.camera_x_cm],
                [display.state.camera_y_cm],
                label="Robot Position",
                parent="y_axis",
                tag="pos_series",
            )


def configure_camera_window_axes():
    dpg.set_axis_limits("x_axis", -50, 50)
    dpg.set_axis_limits("y_axis", -50, 50)


def update_camera_window(display):
    with display.lock:
        last_camera_data = display.state.last_camera_data
        camera_x_cm = display.state.camera_x_cm
        camera_y_cm = display.state.camera_y_cm

    dpg.set_value("camera_text", f"Camera: {last_camera_data}")
    dpg.set_value("pos_series", [[camera_x_cm], [camera_y_cm]])
