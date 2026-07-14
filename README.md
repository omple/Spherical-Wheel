# Spherical Wheel

This repository contains two parts that work together:

- `arduino/robot_firmware/` runs on the robot controller and drives the motors, optical flow sensor, and M5Stick display.
- `python/` runs on the laptop and provides the controller UI, camera support, WiFi communication, and robot state display.

## Repository Layout

- `arduino/robot_firmware/robot_firmware.ino` is the Arduino sketch you upload to the microcontroller.
- `arduino/robot_firmware/config.h` contains the main robot constants and pin assignments.
- `arduino/robot_firmware/src/local_lib/` contains reusable firmware code used by the sketch.
- `python/src/mypkg/main.py` is the main laptop entry point.
- `python/src/config.toml` stores the laptop configuration for controller IDs, WiFi, robot mode, and camera settings.

## Arduino Firmware

Open `arduino/robot_firmware/robot_firmware.ino` in the Arduino IDE and upload it to the board.

Before uploading, make sure the required libraries are installed in the Arduino IDE:

- `M5StickCPlus`
- `Dynamixel2Arduino`

The project also includes local firmware sources under `arduino/robot_firmware/src/local_lib/`, so those files do not need to be installed separately.

The Arduino sketch handles:

- motor initialization and wheel kinematics
- optical flow updates
- WiFi UDP communication with the laptop
- M5Stick screen updates and button handling

If you need to change robot constants, edit `arduino/robot_firmware/config.h`.

## Laptop Software

The Python code provides the laptop-side features:

- controller input handling
- WiFi communication with the robot
- camera and calibration support
- robot frame / UI display

Run the laptop app from the `python/` folder with:

```powershell
python src/mypkg/main.py
```

## Install Python Dependencies

Create or activate your Python environment, then install the package from inside the `python/` directory:

```powershell
python -m pip install --upgrade pip setuptools wheel
python -m pip install .
```

The package metadata in `python/pyproject.toml` installs these dependencies:

- `toml`
- `hidapi`
- `pyserial`
- `numpy`
- `opencv-python`
- `dearpygui`
- `imgui-bundle`

## Notes

- The default WiFi settings and controller IDs are defined in `python/src/config.toml`.
- The Arduino and Python sides must agree on the WiFi SSID, password, and UDP port.

Additional controller reference: https://web.archive.org/web/20210301230721/https://www.psdevwiki.com/ps4/DS4-USB
