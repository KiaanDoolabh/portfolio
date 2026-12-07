# GPS / IMU Data Logger (Raspberry Pi Pico 2)

A battery-powered data logger with a desktop dashboard, built by a team for **ECEN 4013** (Team 8, Project 2) at Oklahoma State University, Fall 2026. The Pico 2 reads GPS position and 9-axis orientation, writes 4 rows per second to CSV on a microSD card, and streams live data over USB or Bluetooth.

**My part was the PCB layout.** The carrier board is in [`../PCB-Designs/gps-imu-logger-pcb`](../PCB-Designs/gps-imu-logger-pcb). The firmware and GUI here are the team's shared code.

## Hardware

| Part | Interface |
|---|---|
| Raspberry Pi Pico 2 (RP2350) | — |
| Adafruit PA1010D GPS | I²C0 (GP4/GP5), NMEA GGA/RMC with checksum validation |
| Adafruit BNO085 IMU | I²C0, SH-2 reports: rotation vector, accelerometer, gyroscope, magnetometer |
| microSD breakout | SPI0 (GP16–19), card-detect on GP22, FatFs |
| HC-06 Bluetooth | UART0 (GP0/GP1), 9600 baud |
| PowerBoost 1000C + LiPo | 5 V into VSYS through a Schottky diode |

## Firmware (`*.cpp`, C++ / Pico SDK)

- `gps.cpp`: configures the GPS module (PMTK commands), parses NMEA sentences and converts ddmm.mmmm coordinates to decimal degrees.
- `imu.cpp`: driver for the BNO085's SH-2 protocol. It splits packets that contain several reports, scales fixed-point values, and turns reports back on if the sensor resets itself.
- `logger.cpp`: opens a new CSV file on the SD card for each recording session, with 26 columns (UTC time, position, satellites, HDOP, yaw/pitch/roll, accelerometer, gyroscope, magnetometer, temperature).
- `Senior_Design_1.cpp`: main loop.
  - Sends output to USB, Bluetooth or both.
  - Accepts serial commands to start and stop recording.
  - Streams `$DATA` lines to the GUI.
  - Shows its status with LED patterns.

## Desktop GUI (`gui/`, Python / PyQt)

The GUI finds the Pico's serial port by itself and parses the `$DATA` stream on a background thread. It shows live GPS and IMU values and can start or stop recording remotely. See [`gui/README.md`](gui/README.md).

## Building

```bash
git clone https://github.com/carlk3/no-OS-FatFS-SD-SDIO-SPI-RPi-Pico.git lib/sd_fatfs
mkdir build && cd build
cmake .. -DPICO_BOARD=pico2 && make
# copy build/Senior_Design_1.uf2 to the Pico in BOOTSEL mode
```

Team 8: firmware and GUI by the team; PCB layout by Kiaan Doolabh.
