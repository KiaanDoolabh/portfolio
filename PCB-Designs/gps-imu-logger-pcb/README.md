# ECEN 4013 Team 8 – PCB layout (Rev A, placement only)

Open `ECEN4013_Team8_PCB.kicad_pro` in KiCad 7, 8 or 9. Newer versions convert the file when you save.

Every part is placed and every pad already has its net, so the **ratsnest shows exactly what to
route**. There are no tracks yet. DRC: **0 violations, 35 unrouted connections**.

- Board: **68.1 × 77.6 mm**, 2 layers, 1.6 mm, 3 mm corner radius
- Footprint library: `Team8.pretty` (registered in the project's `fp-lib-table`)
- Net classes: `Power` (GND, +3V3, VSYS, +5V_BOOST) at 0.6 mm, `Default` at 0.25 mm
- Every module **plugs into female socket headers**, so any of them can be pulled out without
  desoldering (see "Socket headers" below)

## Parts

| Ref | Part | Where | Notes |
|---|---|---|---|
| U1 | Raspberry Pi Pico 2 | top-left, USB on top edge | Same footprint as Pico W / Pico 2 W |
| U2 | Adafruit Mini GPS PA1010D (#4415) | top-right | Antenna faces up; keep the case lid over it non-metal |
| U3 | Adafruit BNO085 IMU (#4754) | middle-right | ~30 mm from the PowerBoost inductor to keep the magnetometer clean |
| U4 | Adafruit micro SD SPI/SDIO (#4682) | bottom-left | Card sticks out past the bottom edge, so the case needs a slot there |
| U5 | Adafruit PowerBoost 1000C (#2465) | bottom-right | Charge USB on the right edge, battery JST on the bottom edge |
| U6 | OSEPP HC-06 (BTM-01) | middle | Stands upright in its socket, like on the breadboard |
| D1 | 1N5817 / 1N5819 Schottky (DO-41) | below U6 | PowerBoost 5 V → Pico VSYS |
| J1 | 1×2 male header | below U6 | Off-board power switch |
| D2, R1 | 3 mm LED + 330 Ω | below U6 | Optional GPS status LED on GP15 |

## Socket headers

The modules aren't soldered to the board. Standard 0.1" (2.54 mm) **female socket headers**
(8.5 mm tall) are soldered into the module footprints, and each module's existing male pins plug
into them. The holes are the same 1.0 mm drill either way, so this doesn't change the routing.

| Module | Sockets to solder on the board |
|---|---|
| U1 Pico 2 | 2 × 1×20 |
| U2 GPS | 2 × 1×6 (only the VIN/GND/SCL/SDA row is wired; the second row just holds it steady) |
| U3 IMU | 2 × 1×6 (same as the GPS) |
| U4 micro SD | 1 × 1×9 |
| U5 PowerBoost | 1 × 1×8 |
| U6 HC-06 | 1 × 1×6, vertical |

That's 87 socket positions in total. Female headers lose a position wherever you cut them, so buy
the exact lengths or a few extra strips. Each module needs its male header soldered on, which yours
already have from the breadboard. D1, D2, R1 and J1 stay soldered directly to the board.

Footprint positions for U2–U5 come from Adafruit's own Eagle board files. The Pico comes from the
Raspberry Pi datasheet. Every module's own mounting holes are drilled through the main board
(Pico M2 = 2.2 mm, Adafruit M2.5 = 2.7 mm), so one standoff can hold the module, the board and the
case. The modules now sit about 11 mm above the board, so use 11 mm standoffs (M2 for the Pico,
M2.5 for the Adafruit boards). The four outer-corner holes work as case mounts.

## Connections (matches the firmware in the repo)

| Net | Pads |
|---|---|
| +3V3 | U1.36 (3V3_OUT), U2.1 (VIN), U3.1 (VIN), U4.1 (3V) |
| +5V_BOOST | U5.8 (5V), D1.2 (A) |
| VSYS | U1.39 (VSYS), U6.2 (VCC), D1.1 (K) |
| GND | U1 GND pins (3, 8, 13, 18, 23, 28, 33, 38), U2.3, U3.3, U4.2, U5.5, U5.7, U6.3, J1.2, D2.1 (K) |
| I2C_SDA | U1.6 (GP4), U2.5 (SDA), U3.5 (SDA) |
| I2C_SCL | U1.7 (GP5), U2.4 (SCL), U3.4 (SCL) |
| BT_TX | U1.1 (GP0) → U6.5 (HC-06 RXD) |
| BT_RX | U1.2 (GP1) ← U6.4 (HC-06 TXD) |
| SD_SCK | U1.24 (GP18), U4.3 (CLK) |
| SD_MOSI | U1.25 (GP19), U4.5 (SI) |
| SD_MISO | U1.21 (GP16), U4.4 (SO) |
| SD_CS | U1.22 (GP17), U4.6 (CS) |
| SD_DET | U1.29 (GP22), U4.9 (DET) |
| PB_EN | U5.4 (EN), J1.1 |
| STATUS_LED | U1.20 (GP15), R1.1 |
| LED_A | R1.2, D2.2 (A) |

The second headers on the GPS and IMU (PPS/TX/RX/WAKE, BOOT/PS0/PS1/RST/DI/CS) have pads but no
nets. That way the modules still fit if both pin rows were soldered.

## Check before ordering

1. **HC-06 pinout and height.** The pinout comes from OSEPP's BTM-01 schematic: 1 = NC, 2 = VCC (feeds
   the module's own 3.3 V regulator), 3 = GND, 4 = TXD, 5 = RXD, 6 = NC. Confirm which end is pin 1
   against the module's silkscreen. The module plugs in standing upright, with its parts facing the
   top edge of the board. Its 17 × 37 mm size is an estimate, so measure it. Standing up, it's the
   tallest thing on the board (about 48 mm), so it sets the case height.
2. **HC-06 power** is VSYS (~4.9 V) instead of 3V3. This keeps load off the Pico's 3.3 V regulator
   and stays inside the module's 3.3–5 V rating. Move U6.2 to +3V3 if you'd rather match the breadboard.
3. **D1** follows the Pico datasheet's advice for powering VSYS from an external supply. It stops the
   Pico's USB 5 V from feeding back into the PowerBoost output when both are connected.
4. **J1 power switch:** the PowerBoost turns **off** when EN is shorted to GND. So a closed switch means
   off, and an open switch means on.
5. **D2/R1** are optional. The firmware doesn't drive GP15 yet (Sprint plan Task 17: GPS
   searching/locked indicator). Without them, the Pico's onboard LED and the GPS module's red PPS
   LED (blinks once a second when it has a fix) are the only indicators.
6. The LiPo isn't on the board. It plugs into the PowerBoost's JST at the bottom edge and can sit
   under the board in the case.

## Routing tips

- Put a GND pour on the bottom layer and stitch it to the GND pads. The HC-06 antenna now sits
  well above the board, so no keepout area is needed.
- I2C (GP4/GP5) runs to two modules on the right; SPI (GP16–19, GP22) runs straight down to the SD header.
- Keep the PowerBoost's 5 V and GND traces wide (Power net class) and short to D1.

## 3D model

Every footprint has a STEP model in `3dmodels/`, linked as `${KIPRJMOD}/3dmodels/...`, so they
travel with the project folder. Open the PCB and press **Alt+3** (View → 3D Viewer).

- **GPS, IMU, SD, PowerBoost:** Adafruit's official models (Adafruit_CAD_Parts). They're shifted
  to line up with the footprints and recolored to match the real boards. The GPS model's optional
  CR1220 coin-cell holder is removed because Adafruit doesn't populate it.
- **Pico 2, HC-06, diode, LED, resistor, headers:** simple models built to the datasheet dimensions.
  These parts have no public STEP model reachable from here. The HC-06 uses the same 17 × 37 mm
  estimate as the footprint.
- **Stack-up:** an 8.5 mm female socket on the board, plus the module's own 2.54 mm male-header
  plastic, puts every module's board about **11 mm** above the main board. The tallest module is
  the GPS at about 19 mm. The upright HC-06 reaches about 48 mm. Pin tails stick out about
  1.5 mm below the board.
- `ECEN4013_Team8_PCB_assembly.step` is the whole populated board, exported from KiCad
  (File → Export → STEP). Import it into Fusion, SolidWorks or Onshape to design the case around it.

`tools/build_3d.py` rebuilds the models (CadQuery).

## Adding a schematic later

If you draw the schematic in KiCad, use the same references (U1–U6, D1, D2, R1, J1) and the
`Team8:` footprints. When you run *Update PCB from Schematic*, tick
**"Re-link footprints to schematic symbols based on their reference designators"**. That keeps this
placement.

`tools/gen_pcb.py` regenerates the board from scratch. It's only needed for big placement changes;
small moves are easier to make in KiCad directly.
