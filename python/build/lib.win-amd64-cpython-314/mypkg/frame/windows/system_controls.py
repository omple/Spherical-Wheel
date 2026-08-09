import dearpygui.dearpygui as dpg


def initialize_system_controls_window(display):
    display.state.connected = False
    display.state.enabled = False


def build_system_controls_window(display):
    with dpg.window(label="System Controls", pos=(20, 40), width=300, height=290):
        dpg.add_text(f"Connected: {display.state.connected}", tag="connected_text")
        dpg.add_text(f"Enabled: {display.state.enabled}", tag="enabled_text")
        dpg.add_text(f"System Source: {display.state.system_data_source}", tag="system_source_text")
        dpg.add_text(f"Robot Source: {display.state.robot_data_source}", tag="robot_source_text")
        dpg.add_text(f"Camera Source: {display.state.camera_data_source}", tag="camera_source_text")

        dpg.add_button(label="Start", tag="start_button", callback=display.connect_callback)
        dpg.add_button(label="Disable", tag="disable_button", callback=display.disable_callback)
        dpg.add_button(label="Quit", tag="quit_button", callback=display.quit_callback)
        dpg.add_button(label="Zero Sensor/Position", tag="zero_button", callback=display.zero_callback)


def update_system_controls_window(display):
    with display.lock:
        connected = display.state.connected
        enabled = display.state.enabled

    dpg.set_value("connected_text", f"Connected: {connected}")
    dpg.set_value("enabled_text", f"Enabled: {enabled}")
    dpg.set_value("system_source_text", f"System Source: {display.state.system_data_source}")
    dpg.set_value("robot_source_text", f"Robot Source: {display.state.robot_data_source}")
    dpg.set_value("camera_source_text", f"Camera Source: {display.state.camera_data_source}")

    dpg.configure_item("start_button", enabled=not enabled)
    dpg.configure_item("disable_button", enabled=enabled)
