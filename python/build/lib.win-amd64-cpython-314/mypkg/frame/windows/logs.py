import dearpygui.dearpygui as dpg


def initialize_logs_window(display):
    return None


def build_logs_window(display):
    with dpg.window(label="Logs", pos=(340, 510), width=740, height=180):
        dpg.add_text("System log")


def update_logs_window(display):
    return None
