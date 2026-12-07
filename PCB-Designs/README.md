# PCB Designs (KiCad)

Printed circuit boards I've laid out in KiCad for Electrical and Computer Engineering courses at Oklahoma State University.

## 1. Dual-rail adjustable DC power supply – [`dc-power-supply/`](dc-power-supply)

A linear bench supply that produces adjustable **positive and negative** rails from a transformer input. The schematic, layout and fabrication files are complete.

<p align="center"><img src="docs/dc_power_supply.png" width="560" alt="DC power supply PCB (rendered from the Gerber files)"></p>

- **Rectify and filter:**
  - GBU4K bridge rectifier
  - 2200 µF bulk capacitor on each rail
- **Regulate:**
  - LM317 for the positive rail and LM337 for the negative rail
  - each sets its voltage with a 240 Ω resistor plus an external potentiometer on a screw terminal
  - 1 µF and 100 µF capacitors on the input and output for stability
- **Board:**
  - 2-layer through-hole design
  - screw terminals for the AC input, the adjust pots and the ±V/GND outputs
- **Fabrication output:** Gerber and drill files are in `dc-power-supply/gerbers/`, ready to send to a board house.

## 2. GPS / IMU data-logger carrier board – [`gps-imu-logger-pcb/`](gps-imu-logger-pcb)

Team 8 project for ECEN 4013. The team first built this logger on a breadboard. I'm laying out the PCB, and a teammate is routing it. **Status: placement done, routing in progress.**

<p align="center"><img src="gps-imu-logger-pcb/preview/3d_iso.png" width="520" alt="3D view of the logger board"></p>

- **Modules:**
  - Raspberry Pi Pico 2
  - PA1010D GPS
  - BNO085 9-DoF IMU
  - microSD breakout
  - HC-06 Bluetooth
  - PowerBoost 1000C LiPo charger/boost
- **Socket headers:** every module plugs into female sockets, so it can be swapped without desoldering.
- **Board:** 68 × 78 mm, 2 layers.
  - Net classes: wide traces for power, standard traces for signals.
  - The IMU sits about 30 mm from the boost converter's inductor to keep its magnetometer reading clean.
- **Footprint library:** a custom `Team8.pretty` library, with module positions taken from the manufacturers' board files.
  - Each module's mounting holes go through the main board, so one standoff holds the module, the board and the case.
- **3D model:** STEP models are in `3dmodels/` for designing the enclosure.
- **Design notes:** connection table, net list and pre-order checklist are in [`gps-imu-logger-pcb/README.md`](gps-imu-logger-pcb/README.md).

## Opening the projects

Open the `.kicad_pro` file in KiCad 8 or newer.
