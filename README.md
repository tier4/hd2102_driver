# HD2102 ROS Driver Package

This package provides a ROS 2 node for reading data from the HD2102 ambient light sensor device via serial communication.

## Overview

The HD2102 driver package implements a ROS 2 node (`HD2102Node`) that reads illuminance values from an HD2102 ambient light sensor connected through a serial port. The node publishes sensor readings to the `/illuminance` topic in the `sensor_msgs/Illuminance` message format.

## Features

- Reads data from HD2102 ambient light sensor via serial communication
- Publishes illuminance values to ROS 2 topics
- Configurable serial port settings (port, baudrate, frame_id)
- Proper resource cleanup with serial port closing on node destruction
- Handles errors gracefully and logs connection status

## Node Information

### Published Topics

- `/illuminance` (`sensor_msgs/Illuminance`) - Publishes illuminance readings from the sensor

### Parameters

- `port` (string, default: `/dev/ttyUSB0`) - Serial port of the device
- `baudrate` (int, default: `38400`) - Baud rate for serial communication
- `frame_id` (string, default: `hd2102_link`) - Frame ID for published messages

## Usage

Build and run the node with:

```bash
colcon build --symlink-install  --cmake-args -DCMAKE_BUILD_TYPE=Release --packages-select hd2102_driver
source install/setup.bash
ros2 run hd2102_driver hd2102_node
# or
ros2 launch hd2102_driver hd2102.launch.xml
```

Or with custom parameters:

```bash
ros2 run hd2102_driver hd2102_node --ros-args -p port:=/dev/ttyACM0 -p baudrate:=9600
# or
ros2 launch hd2102_driver hd2102.launch.xml port:=/dev/ttyACM0 baudrate:=9600
```

## Hardware Setup

### Sensor device setup
The HD2102 sensor must be connected to a USB-to-serial converter via RS232C connector, and the device's SERIAL button should be pressed for data output to start.
See the [manual](https://environmental.senseca.com/wp-content/uploads/document/DeltaOHM-HD2102.1_2-Luxmeter-Datalogger-Manual-en.pdf) for the device details.

### Connected ECU setup
In cases like `Permission denied: '/dev/ttyUSB0'`, the users need to give proper permission to the character device file in the following way.

#### Temporal way

Add read permission for every users:
```bash
sudo chmod 0666 /dev/ttyUSB0
```

#### Persistent way
- Connect the device via a USB-serial converter, and search the `idVendor` and `idProduct` of the converter from `dmesg`.
  E.g.,
  ```bash
  $ sudo dmesg
  ...
  [ 2784.640016] usb 1-1: new full-speed USB device number 9 using xhci_hcd
  [ 2784.774028] usb 1-1: New USB device found, idVendor=0403, idProduct=6015, bcdDevice=10.00
  [ 2784.774030] usb 1-1: New USB device strings: Mfr=1, Product=2, SerialNumber=3
  [ 2784.774031] usb 1-1: Product: USB HS SERIAL CONVERTER
  ...
  ```
  - In this case, we can see `idVendor=0403`, `idProduct=6015`

- Execute the following commands to create a udev rule file and enable it
  ```bash
  # Change idVendor and idProduct according to the value we found in dmesg in the previous step
  $ echo 'SUBSYSTEM=="tty", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6015", MODE="0666"' > /etc/udev/rules.d/99-hd2102.rules
  # [optional] confirm the rule file has valid contents
  # $ udevadm test /etc/udev/rules.d/99-hd2102.rules
  $ sudo udevadm control --reload-rules
  $ sudo udevadm trigger
  ```
