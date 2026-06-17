# Spherical-Wheel

## How to set up

There are two sections, one to set up the arduino code, and one section to set up the python code.

# Arduino
Inside \robot_firmware, the robot_firmware.ino is what is deployed to the microcontroller. From this the code can then use all the other adjacent files in order to properly run.
Inside local library, make sure that all the named libraries are imported via the Arduino software as .zip libraries. From this make sure that the local_lib also has the reusable code for other projects.

## Config.h
config.h will store all the important constants and config for the controller.

# Python
Make sure the correct Python libraries are installed first.
Do this by running:
- python -m pip install --upgrade pip setuptools wheel
- pip install .
Run this in the python terminal in the Spherical-Wheel\python subfolder.

- toml
- hidapi
- pyserial
- imgui-bundle



Additional controller information: https://web.archive.org/web/20210301230721/https://www.psdevwiki.com/ps4/DS4-USB
