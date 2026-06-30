import dearpygui.dearpygui as dpg


def initialize_controller_window(display):
    display.state.controller_left_stick_x = 0.0
    display.state.controller_left_stick_y = 0.0


def build_controller_window(display):
    with dpg.window(label="Controller", pos=(780, 40), width=300, height=380):
        dpg.add_text("Controller status")
        dpg.add_text(
            f"Controller: {'Connected' if display.controller is not None else 'Not connected'}",
            tag="controller_status_text",
        )
        dpg.add_text(
            f"Left Stick: x={display.state.controller_left_stick_x:.2f}, y={display.state.controller_left_stick_y:.2f}",
            tag="left_stick_text",
        )
        with dpg.plot(label="Left Stick Position", height=250, width=250):
            dpg.add_plot_legend()
            dpg.add_plot_axis(dpg.mvXAxis, label="X Axis", tag="left_stick_x_axis")
            dpg.add_plot_axis(dpg.mvYAxis, label="Y Axis", tag="left_stick_y_axis")
            dpg.add_line_series(
                [0.0, display.state.controller_left_stick_x],
                [0.0, display.state.controller_left_stick_y],
                label="Stick Vector",
                parent="left_stick_y_axis",
                tag="left_stick_line",
            )


def configure_controller_window_axes():
    dpg.set_axis_limits("left_stick_x_axis", -1, 1)
    dpg.set_axis_limits("left_stick_y_axis", -1, 1)


def update_controller_window(display):
    with display.lock:
        left_x = display.state.controller_left_stick_x
        left_y = display.state.controller_left_stick_y
        controller_present = display.controller is not None

    dpg.set_value("controller_status_text", f"Controller: {'Connected' if controller_present else 'Not connected'}")
    dpg.set_value("left_stick_text", f"Left Stick: x={left_x:.2f}, y={left_y:.2f}")
    dpg.set_value("left_stick_line", [[0.0, left_x], [0.0, left_y]])
