import numpy as np
from imgui_bundle import imgui, implot
import math


class RobotUI:
    def __init__(self):
        self.camera_pos = [0.0, 0.0]
        self.sensor_pos = [0.0, 0.0]
        self.joystick_x = 0.0
        self.joystick_y = 0.0
        self.grid_size = 200.0
        self.grid_range = 50.0  # +/- 50 units
        self.history_x = []
        self.history_y = []
        self.max_history = 100
        
    def update_positions(self, camera_pos, sensor_pos):
        """Update position data from camera and sensor"""
        self.camera_pos = camera_pos
        self.sensor_pos = sensor_pos
    
    def update_joystick(self, x, y):
        """Update joystick input"""
        self.joystick_x = x
        self.joystick_y = y
        self.history_x.append(x)
        self.history_y.append(y)
        if len(self.history_x) > self.max_history:
            self.history_x.pop(0)
            self.history_y.pop(0)
    
    def draw_grid_with_positions(self):
        """Draw grid with camera and sensor position markers"""
        draw_list = imgui.get_window_draw_list()
        canvas_pos = imgui.get_cursor_screen_pos()
        canvas_size = [self.grid_size, self.grid_size]
        canvas_end = [canvas_pos[0] + canvas_size[0], canvas_pos[1] + canvas_size[1]]
        
        # Background
        draw_list.add_rect_filled(canvas_pos[0], canvas_pos[1], canvas_end[0], canvas_end[1], 
                                   imgui.get_color_u32_rgba(0.2, 0.2, 0.2, 1.0))
        
        # Grid lines
        grid_lines = 10
        for i in range(grid_lines + 1):
            x = canvas_pos[0] + (i / grid_lines) * canvas_size[0]
            y = canvas_pos[1] + (i / grid_lines) * canvas_size[1]
            draw_list.add_line(x, canvas_pos[1], x, canvas_end[1], 
                              imgui.get_color_u32_rgba(0.4, 0.4, 0.4, 0.5), 1.0)
            draw_list.add_line(canvas_pos[0], y, canvas_end[0], y, 
                              imgui.get_color_u32_rgba(0.4, 0.4, 0.4, 0.5), 1.0)
        
        # Center crosshair
        center_x = canvas_pos[0] + canvas_size[0] / 2
        center_y = canvas_pos[1] + canvas_size[1] / 2
        draw_list.add_line(center_x - 10, center_y, center_x + 10, center_y,
                          imgui.get_color_u32_rgba(0.5, 0.5, 0.5, 0.7), 1.0)
        draw_list.add_line(center_x, center_y - 10, center_x, center_y + 10,
                          imgui.get_color_u32_rgba(0.5, 0.5, 0.5, 0.7), 1.0)
        
        # Convert positions to screen coordinates
        def world_to_screen(world_pos):
            screen_x = canvas_pos[0] + canvas_size[0] / 2 + (world_pos[0] / self.grid_range) * (canvas_size[0] / 2)
            screen_y = canvas_pos[1] + canvas_size[1] / 2 - (world_pos[1] / self.grid_range) * (canvas_size[1] / 2)
            return [screen_x, screen_y]
        
        # Draw camera position (blue circle)
        cam_screen = world_to_screen(self.camera_pos)
        draw_list.add_circle_filled(cam_screen[0], cam_screen[1], 5.0, 
                                    imgui.get_color_u32_rgba(0.0, 0.5, 1.0, 1.0))
        draw_list.add_circle(cam_screen[0], cam_screen[1], 5.0,
                            imgui.get_color_u32_rgba(0.2, 0.7, 1.0, 1.0), 1, 8)
        
        # Draw sensor position (red square)
        sensor_screen = world_to_screen(self.sensor_pos)
        size = 5.0
        draw_list.add_rect_filled(sensor_screen[0] - size, sensor_screen[1] - size,
                                  sensor_screen[0] + size, sensor_screen[1] + size,
                                  imgui.get_color_u32_rgba(1.0, 0.2, 0.2, 1.0))
        draw_list.add_rect(sensor_screen[0] - size, sensor_screen[1] - size,
                          sensor_screen[0] + size, sensor_screen[1] + size,
                          imgui.get_color_u32_rgba(1.0, 0.5, 0.5, 1.0), 1)
        
        # Reserve space for the canvas
        imgui.dummy(canvas_size[0], canvas_size[1])
        
        # Add position text
        imgui.text(f"Camera Pos: ({self.camera_pos[0]:.2f}, {self.camera_pos[1]:.2f})")
        imgui.text(f"Sensor Pos: ({self.sensor_pos[0]:.2f}, {self.sensor_pos[1]:.2f})")
    
    def draw_polar_joystick(self):
        """Draw polar graph of joystick input"""
        draw_list = imgui.get_window_draw_list()
        canvas_pos = imgui.get_cursor_screen_pos()
        canvas_size = 200.0
        canvas_end = [canvas_pos[0] + canvas_size, canvas_pos[1] + canvas_size]
        
        # Background
        draw_list.add_rect_filled(canvas_pos[0], canvas_pos[1], canvas_end[0], canvas_end[1],
                                  imgui.get_color_u32_rgba(0.2, 0.2, 0.2, 1.0))
        
        center_x = canvas_pos[0] + canvas_size / 2
        center_y = canvas_pos[1] + canvas_size / 2
        radius = canvas_size / 2 - 10
        
        # Draw polar grid circles
        for i in range(1, 5):
            r = radius * (i / 4)
            draw_list.add_circle(center_x, center_y, r, 
                                imgui.get_color_u32_rgba(0.4, 0.4, 0.4, 0.5), 16, 1)
        
        # Draw axis lines
        draw_list.add_line(center_x - radius - 5, center_y, center_x + radius + 5, center_y,
                          imgui.get_color_u32_rgba(0.5, 0.5, 0.5, 0.7), 1)
        draw_list.add_line(center_x, center_y - radius - 5, center_x, center_y + radius + 5,
                          imgui.get_color_u32_rgba(0.5, 0.5, 0.5, 0.7), 1)
        
        # Draw history trail
        for i in range(len(self.history_x) - 1):
            angle1 = math.atan2(self.history_y[i], self.history_x[i])
            magnitude1 = min(math.sqrt(self.history_x[i]**2 + self.history_y[i]**2), 1.0)
            x1 = center_x + magnitude1 * radius * math.cos(angle1)
            y1 = center_y - magnitude1 * radius * math.sin(angle1)
            
            angle2 = math.atan2(self.history_y[i+1], self.history_x[i+1])
            magnitude2 = min(math.sqrt(self.history_x[i+1]**2 + self.history_y[i+1]**2), 1.0)
            x2 = center_x + magnitude2 * radius * math.cos(angle2)
            y2 = center_y - magnitude2 * radius * math.sin(angle2)
            
            alpha = (i / len(self.history_x)) * 0.7
            draw_list.add_line(x1, y1, x2, y2,
                              imgui.get_color_u32_rgba(0.2, 1.0, 0.2, alpha), 1)
        
        # Draw current joystick position
        if len(self.history_x) > 0:
            angle = math.atan2(self.joystick_y, self.joystick_x)
            magnitude = min(math.sqrt(self.joystick_x**2 + self.joystick_y**2), 1.0)
            x = center_x + magnitude * radius * math.cos(angle)
            y = center_y - magnitude * radius * math.sin(angle)
            
            draw_list.add_circle_filled(x, y, 6.0,
                                       imgui.get_color_u32_rgba(0.0, 1.0, 0.0, 1.0))
            draw_list.add_circle(x, y, 6.0,
                                imgui.get_color_u32_rgba(0.5, 1.0, 0.5, 1.0), 1, 8)
            
            # Line from center to point
            draw_list.add_line(center_x, center_y, x, y,
                              imgui.get_color_u32_rgba(0.0, 1.0, 0.0, 0.8), 2)
        
        # Reserve space for canvas
        imgui.dummy(canvas_size, canvas_size)
        
        # Add magnitude and angle info
        magnitude = math.sqrt(self.joystick_x**2 + self.joystick_y**2)
        angle_deg = math.degrees(math.atan2(self.joystick_y, self.joystick_x))
        imgui.text(f"Joystick: X={self.joystick_x:.3f}, Y={self.joystick_y:.3f}")
        imgui.text(f"Magnitude: {magnitude:.3f}, Angle: {angle_deg:.1f}°")
    
    def render(self):
        """Main render loop for the UI"""
        imgui.new_frame()
        
        imgui.set_next_window_position(0, 0, imgui.ImGuiCond_FirstUseEver)
        imgui.set_next_window_size(900, 700, imgui.ImGuiCond_FirstUseEver)
        
        if imgui.begin("Robot Control Panel", (True,), imgui.ImGuiWindowFlags_NoMove):
            if imgui.begin_table("main_layout", 2, imgui.ImGuiTableFlags_Resizable):
                
                # Left column - Position Grid
                imgui.table_next_column()
                imgui.text("Position Tracking (Grid View)")
                imgui.separator()
                self.draw_grid_with_positions()
                
                # Right column - Joystick Polar
                imgui.table_next_column()
                imgui.text("Joystick Input (Polar View)")
                imgui.separator()
                self.draw_polar_joystick()
                
                imgui.end_table()
            
            imgui.end()
        
        imgui.end_frame()
