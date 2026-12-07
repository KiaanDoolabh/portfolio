#!/usr/bin/env python3
"""Generate the ECEN 4013 Team 8 PCB placement (KiCad 7 format, opens in KiCad 7/8/9).

Footprints are placed and every pad carries its net, so the ratsnest shows what
to route. No tracks are drawn.
"""
import json, math, os, sys, uuid

OUT = sys.argv[1]
PROJ = "ECEN4013_Team8_PCB"
LIB = "Team8"
OX, OY = 100.0, 50.0          # board top-left corner on the KiCad page
W, H = 68.0, 77.5             # board size (mm)
CORNER_R = 3.0

def u():
    return str(uuid.uuid4())

def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

# ---------------------------------------------------------------- nets
NETS = ["", "GND", "+3V3", "VSYS", "+5V_BOOST", "I2C_SDA", "I2C_SCL",
        "BT_TX", "BT_RX", "SD_SCK", "SD_MOSI", "SD_MISO", "SD_CS", "SD_DET",
        "PB_EN", "STATUS_LED", "LED_A"]
NET_ID = {n: i for i, n in enumerate(NETS)}

# ---------------------------------------------------------------- footprint builder
class FP:
    def __init__(self, name, descr):
        self.name, self.descr = name, descr
        self.pads, self.gfx = [], []
        self.ref_at = (0, 0)
        self.val_at = (0, 0)
        self.ref_size = 1.0
        self.val_hide = False

    def pad(self, num, x, y, func="", shape=None, size=1.7, drill=1.0, kind="thru_hole"):
        if shape is None:
            shape = "rect" if num == "1" else "circle"
        self.pads.append(dict(num=num, x=x, y=y, func=func, shape=shape, size=size,
                              drill=drill, kind=kind))

    def line(self, x1, y1, x2, y2, layer="F.SilkS", w=0.12):
        self.gfx.append(f'(fp_line (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) '
                        f'(stroke (width {f(w)}) (type solid)) (layer "{layer}") (tstamp {u()}))')

    def rect(self, x1, y1, x2, y2, layer="F.SilkS", w=0.12):
        self.gfx.append(f'(fp_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) '
                        f'(stroke (width {f(w)}) (type solid)) (fill none) (layer "{layer}") (tstamp {u()}))')

    def circle(self, cx, cy, r, layer="F.SilkS", w=0.12):
        self.gfx.append(f'(fp_circle (center {f(cx)} {f(cy)}) (end {f(cx + r)} {f(cy)}) '
                        f'(stroke (width {f(w)}) (type solid)) (fill none) (layer "{layer}") (tstamp {u()}))')

    def text(self, s, x, y, layer="F.Fab", size=1.0, th=0.15, rot=0):
        self.gfx.append(('TEXT', s, x, y, layer, size, th, rot))

    def body(self, x1, y1, x2, y2, silk=True, crt_margin=0.25):
        """Module outline on Fab (+ SilkS) and courtyard."""
        self.rect(x1, y1, x2, y2, "F.Fab", 0.1)
        if silk:
            self.rect(x1, y1, x2, y2, "F.SilkS", 0.12)
        self.crt = (x1 - crt_margin, y1 - crt_margin, x2 + crt_margin, y2 + crt_margin)

    def sexpr(self, ref, value, at=None, rot=0, nets=None, lib_file=False):
        L = []
        name = self.name if lib_file else f"{LIB}:{self.name}"
        L.append(f'(footprint "{name}"')
        if lib_file:
            L.append('  (version 20221018) (generator pcbnew)')
        L.append('  (layer "F.Cu")')
        if not lib_file:
            L.append(f'  (tstamp {u()})')
            L.append(f'  (at {f(at[0])} {f(at[1])}{" " + f(rot) if rot else ""})')
        L.append(f'  (descr "{self.descr}")')
        L.append('  (attr through_hole)')
        ta = f" {f(rot)}" if rot else ""
        L.append(f'  (fp_text reference "{ref}" (at {f(self.ref_at[0])} {f(self.ref_at[1])}{ta}) (layer "F.SilkS")'
                 f' (effects (font (size {f(self.ref_size)} {f(self.ref_size)}) (thickness {f(self.ref_size*0.15)}))) (tstamp {u()}))')
        L.append(f'  (fp_text value "{value}" (at {f(self.val_at[0])} {f(self.val_at[1])}{ta}) (layer "F.Fab")'
                 f'{" hide" if self.val_hide else ""} (effects (font (size 1 1) (thickness 0.15))) (tstamp {u()}))')
        for g in self.gfx:
            if isinstance(g, tuple):
                _, s, x, y, layer, size, th, r = g
                rr = (r + rot) % 360
                rs = f" {f(rr)}" if rr else ""
                L.append(f'  (fp_text user "{s}" (at {f(x)} {f(y)}{rs}) (layer "{layer}")'
                         f' (effects (font (size {f(size)} {f(size)}) (thickness {f(th)}))) (tstamp {u()}))')
            else:
                L.append("  " + g)
        x1, y1, x2, y2 = self.crt
        L.append(f'  (fp_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.05) (type solid))'
                 f' (fill none) (layer "F.CrtYd") (tstamp {u()}))')
        for p in self.pads:
            ang = f" {f(rot)}" if rot else ""
            if p["kind"] == "np_thru_hole":
                L.append(f'  (pad "" np_thru_hole circle (at {f(p["x"])} {f(p["y"])}{ang}) (size {f(p["size"])} {f(p["size"])})'
                         f' (drill {f(p["drill"])}) (layers "*.Cu" "*.Mask") (tstamp {u()}))')
                continue
            net = ""
            if nets and not lib_file and p["num"] in nets:
                n = nets[p["num"]]
                net = f' (net {NET_ID[n]} "{n}")'
            func = f' (pinfunction "{p["func"]}") (pintype "passive")' if p["func"] else ""
            L.append(f'  (pad "{p["num"]}" thru_hole {p["shape"]} (at {f(p["x"])} {f(p["y"])}{ang})'
                     f' (size {f(p["size"])} {f(p["size"])}) (drill {f(p["drill"])}) (layers "*.Cu" "*.Mask")'
                     f'{net}{func} (tstamp {u()}))')
        L.append(f'  (model "${{KIPRJMOD}}/3dmodels/{self.name}.step"')
        L.append('    (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        L.append(')')
        return "\n".join(L)

def header_row(fp, xs, y, names, start=1, label_dy=1.9, label=True):
    for i, (x, n) in enumerate(zip(xs, names)):
        fp.pad(str(start + i), x, y, n)
        if label and n:
            fp.text(n, x, y + label_dy, "F.Fab", 0.6, 0.1, 90)

# ---------------------------------------------------------------- footprints
fps = {}

# Raspberry Pi Pico 2 (same footprint as Pico / Pico W / Pico 2 W), USB at top
pico = FP("RPi_Pico2_TH", "Raspberry Pi Pico 2 (also Pico, Pico W, Pico 2 W), 2x20 0.1in through-hole, USB end at top")
pico_names = {1: "GP0", 2: "GP1", 3: "GND", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 8: "GND", 9: "GP6", 10: "GP7",
              11: "GP8", 12: "GP9", 13: "GND", 14: "GP10", 15: "GP11", 16: "GP12", 17: "GP13", 18: "GND", 19: "GP14",
              20: "GP15", 21: "GP16", 22: "GP17", 23: "GND", 24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 28: "GND",
              29: "GP22", 30: "RUN", 31: "GP26", 32: "GP27", 33: "GND", 34: "GP28", 35: "ADC_VREF", 36: "3V3_OUT",
              37: "3V3_EN", 38: "GND", 39: "VSYS", 40: "VBUS"}
for n in range(1, 41):
    if n <= 20:
        x, y = -8.89, -24.13 + (n - 1) * 2.54
        lx = x + 2.2
    else:
        x, y = 8.89, 24.13 - (n - 21) * 2.54
        lx = x - 2.2
    pico.pad(str(n), x, y, pico_names[n])
    pico.text(pico_names[n], lx, y, "F.Fab", 0.6, 0.1)
pico.body(-10.5, -25.5, 10.5, 25.5)
pico.rect(-4.0, -26.8, 4.0, -24.0, "F.Fab", 0.1)              # micro-USB connector
pico.text("USB", 0, -23.0, "F.SilkS", 1.0, 0.15)
pico.text("RPi Pico 2", 0, 0, "F.SilkS", 1.2, 0.18, 90)
for hx in (-5.7, 5.7):
    for hy in (-23.5, 23.5):
        pico.pad("", hx, hy, kind="np_thru_hole", shape="circle", size=2.2, drill=2.2)
pico.ref_at, pico.val_at = (0, -20.5), (0, 20.5)
pico.descr += "; plugs into 2x 1x20 female socket headers"
fps["pico"] = pico

# Adafruit Mini GPS PA1010D (#4415): 25.4 x 25.4, from Adafruit's Eagle board (y flipped)
gps = FP("Adafruit_PA1010D_MiniGPS_4415", "Adafruit Mini GPS PA1010D #4415, both 6-pin headers (from Adafruit PCB files)")
xs = [-6.35, -3.81, -1.27, 1.27, 3.81, 6.35]
header_row(gps, xs, 10.16, ["VIN", "3Vo", "GND", "SCL", "SDA", "RST"], 1, -1.9)
header_row(gps, xs, -10.16, ["GND", "PPS", "VIN", "RX", "TX", "WAKE"], 7, 1.9)
gps.body(-12.7, -12.7, 12.7, 12.7)
gps.circle(0, 0.5, 5.0, "F.Fab", 0.1)
gps.text("PA1010D GPS", 0, -2.0, "F.SilkS", 1.0, 0.15)
gps.text("antenna up - keep sky view", 0, 6.5, "F.Fab", 0.6, 0.1)
for hx in (-10.16, 10.16):
    for hy in (-10.16, 10.16):
        gps.pad("", hx, hy, kind="np_thru_hole", shape="circle", size=2.7, drill=2.7)
gps.ref_at, gps.val_at = (0, 3.5), (0, -4.6)
gps.descr += "; plugs into 2x 1x6 female socket headers"
fps["gps"] = gps

# Adafruit BNO085 (#4754): 25.4 x 22.86
imu = FP("Adafruit_BNO085_4754", "Adafruit 9-DOF BNO085 #4754, both 6-pin headers (from Adafruit PCB files)")
header_row(imu, xs, 8.89, ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"], 1, -1.9)
header_row(imu, xs, -8.89, ["BOOT", "PS0", "PS1", "RST", "DI", "CS"], 7, 1.9)
imu.body(-12.7, -11.43, 12.7, 11.43)
imu.text("BNO085 IMU", 0, -3.0, "F.SilkS", 1.0, 0.15)
imu.text("axes per module silk", 0, 1.8, "F.Fab", 0.6, 0.1)
for hx in (-10.16, 10.16):
    for hy in (-8.89, 8.89):
        imu.pad("", hx, hy, kind="np_thru_hole", shape="circle", size=2.7, drill=2.7)
imu.ref_at, imu.val_at = (0, -0.5), (0, 3.8)
imu.descr += "; plugs into 2x 1x6 female socket headers"
fps["imu"] = imu

# Adafruit micro SD SPI/SDIO (#4682): 25.4 x 22.86, card slot on the +X edge
sd = FP("Adafruit_MicroSD_SPI_SDIO_4682", "Adafruit Micro SD SPI/SDIO breakout #4682, 9-pin header, card slot on the edge opposite the header")
xs9 = [-10.16 + 2.54 * i for i in range(9)]
header_row(sd, xs9, 8.89, ["3V", "GND", "CLK", "SO", "SI", "CS", "DAT1", "DAT2", "DET"], 1, -1.9)
sd.body(-12.7, -11.43, 12.7, 11.43)
sd.rect(-7.17, -15.67, 7.03, 4.8, "F.Fab", 0.1)                # socket + card sticking out past the edge
sd.text("SD CARD", 0, -6.0, "F.SilkS", 1.0, 0.15)
sd.text("card slot this edge", 0, -10.0, "F.Fab", 0.6, 0.1)
for hx in (-10.16, 10.16):
    sd.pad("", hx, -8.89, kind="np_thru_hole", shape="circle", size=2.7, drill=2.7)
sd.ref_at, sd.val_at = (0, -2.5), (0, 1.5)
sd.descr += "; plugs into 1x9 female socket headers"
fps["sd"] = sd

# Adafruit PowerBoost 1000C (#2465): 36.068 x 22.86, USB + JST at the -X end
pb = FP("Adafruit_PowerBoost_1000C_2465", "Adafruit PowerBoost 1000C #2465, 8-pin header (from Adafruit PCB files); micro-USB + JST battery at -X end")
xs8 = [12.827 + 2.54 * i - 18.034 for i in range(8)]
header_row(pb, xs8, 10.16, ["USB", "LIPO", "BAT", "EN", "GND", "LBO", "GND", "5V"], 1, -1.9)
pb.body(-18.034, -11.43, 18.034, 11.43)
pb.rect(-19.2, -3.3, -13.3, 4.4, "F.Fab", 0.1)                 # micro-USB (charge input)
pb.rect(-10.5, -11.43, -4.2, -6.4, "F.Fab", 0.1)               # JST-PH battery jack
pb.circle(6.37, -4.47, 2.5, "F.Fab", 0.1)                      # boost inductor L1
pb.text("PowerBoost 1000C", 2.0, -1.0, "F.SilkS", 1.0, 0.15)
pb.text("BATT", -7.35, -8.9, "F.SilkS", 0.8, 0.12)
pb.text("CHG USB", -14.0, 0.5, "F.SilkS", 0.8, 0.12, 90)
pb.text("L1 (keep IMU away)", 6.37, -8.0, "F.Fab", 0.6, 0.1)
for hy in (-8.89, 8.89):
    pb.pad("", -15.494, hy, kind="np_thru_hole", shape="circle", size=2.7, drill=2.7)
pb.ref_at, pb.val_at = (2.0, 2.5), (2.0, 5.5)
pb.descr += "; plugs into 1x8 female socket headers"
fps["pb"] = pb

# OSEPP HC-06 (BTM-01) in a vertical 1x6 female socket; the module stands upright like on the breadboard
bt = FP("OSEPP_HC06_BTM01_1x6", "OSEPP HC-06 Bluetooth BTM-01 plugged into a vertical 1x6 0.1in female socket header; module stands upright (antenna at the top)")
xs6 = [-6.35, -3.81, -1.27, 1.27, 3.81, 6.35]
header_row(bt, xs6, 0, ["NC", "VCC", "GND", "TXD", "RXD", "NC"], 1, -1.9)
bt.rect(-7.62, -1.27, 7.62, 1.27, "F.SilkS", 0.12)            # socket outline
bt.rect(-8.5, -4.0, 8.5, 1.3, "F.Fab", 0.1)                   # upright module, parts on the -Y face
bt.text("HC-06 BT (upright)", 0, -5.6, "F.SilkS", 0.8, 0.12)
bt.text("verify pinout vs module silk", 0, -8.0, "F.Fab", 0.6, 0.1)
bt.crt = (-8.75, -4.25, 8.75, 1.55)
bt.ref_at, bt.val_at = (0, -7.2), (0, -9.6)
bt.ref_size = 0.8
fps["bt"] = bt

# Schottky diode DO-41, 10.16 mm, pad 1 = cathode
d41 = FP("D_DO-41_P10.16mm_Horizontal", "Schottky diode DO-41 horizontal, 10.16 mm pitch (1N5817/1N5819), pad 1 = cathode")
d41.pad("1", 0, 0, "K", size=2.0, drill=1.1)
d41.pad("2", 10.16, 0, "A", size=2.0, drill=1.1)
d41.rect(2.48, -1.35, 7.68, 1.35, "F.SilkS")
d41.line(3.3, -1.35, 3.3, 1.35, "F.SilkS", 0.3)
d41.line(1.4, 0, 2.48, 0, "F.SilkS")
d41.line(7.68, 0, 8.76, 0, "F.SilkS")
d41.rect(2.48, -1.35, 7.68, 1.35, "F.Fab", 0.1)
d41.crt = (-1.25, -1.6, 11.41, 1.6)
d41.ref_at, d41.val_at = (5.08, 0), (5.08, 2.4)
d41.ref_size = 0.8
d41.val_hide = True
fps["d41"] = d41

# 3 mm LED, pad 1 = cathode
led = FP("LED_D3.0mm", "3 mm through-hole LED, pad 1 = cathode")
led.pad("1", 0, 0, "K", size=1.8, drill=0.9)
led.pad("2", 2.54, 0, "A", size=1.8, drill=0.9)
led.circle(1.27, 0, 2.5, "F.SilkS")
led.circle(1.27, 0, 1.5, "F.Fab", 0.1)
led.crt = (-1.5, -2.75, 4.04, 2.75)
led.ref_at, led.val_at = (-3.2, 0), (1.27, 3.5)
led.ref_size = 0.8
led.val_hide = True
fps["led"] = led

# Axial resistor 1/4 W, 7.62 mm
res = FP("R_Axial_P7.62mm_Horizontal", "Axial resistor 1/4 W, 7.62 mm pitch")
res.pad("1", 0, 0, "", shape="circle", size=1.6, drill=0.8)
res.pad("2", 7.62, 0, "", shape="circle", size=1.6, drill=0.8)
res.rect(1.66, -0.9, 5.96, 0.9, "F.SilkS")
res.rect(1.66, -0.9, 5.96, 0.9, "F.Fab", 0.1)
res.crt = (-1.05, -1.15, 8.67, 1.15)
res.ref_at, res.val_at = (3.81, 0), (3.81, 2.0)
res.ref_size = 0.8
res.val_hide = True
fps["res"] = res

# 1x2 header for the off-board power switch
j2 = FP("PinHeader_1x02_P2.54mm", "1x2 0.1in header - off-board power switch (PowerBoost EN to GND = off)")
j2.pad("1", 0, 0, "EN")
j2.pad("2", 2.54, 0, "GND")
j2.rect(-1.27, -1.27, 3.81, 1.27, "F.SilkS")
j2.crt = (-1.52, -1.52, 4.06, 1.52)
j2.ref_at, j2.val_at = (4.9, 0), (1.27, 2.4)
j2.ref_size = 0.8
j2.val_hide = True
j2.text("PWR SW", 1.27, -2.0, "F.Fab", 0.7, 0.1)
fps["j2"] = j2

def mhole(name, drill, descr):
    m = FP(name, descr)
    m.pad("", 0, 0, kind="np_thru_hole", shape="circle", size=drill, drill=drill)
    m.circle(0, 0, drill / 2 + 0.6, "F.Fab", 0.1)
    r = drill / 2 + 0.5
    m.crt = (-r, -r, r, r)
    m.ref_at, m.val_at = (0, -r - 1.0), (0, r + 1.0)
    return m
# fps["m25"] = mhole("MountingHole_2.7mm_M2.5", 2.7, "M2.5 mounting hole (NPTH), lines up with an Adafruit module corner hole")
# fps["m2"] = mhole("MountingHole_2.2mm_M2", 2.2, "M2 mounting hole (NPTH), lines up with the Pico mounting hole")

# ---------------------------------------------------------------- placement (board coords, mm from top-left)
P = []  # (fp key, ref, value, x, y, rot, nets)
P.append(("pico", "U1", "RPi_Pico_2", 11.5, 26.5, 0, {
    "1": "BT_TX", "2": "BT_RX", "6": "I2C_SDA", "7": "I2C_SCL", "20": "STATUS_LED",
    "21": "SD_MISO", "22": "SD_CS", "24": "SD_SCK", "25": "SD_MOSI", "29": "SD_DET",
    "36": "+3V3", "39": "VSYS",
    **{str(n): "GND" for n in (3, 8, 13, 18, 23, 28, 33, 38)}}))
P.append(("bt", "U6", "HC-06_OSEPP_BTM-01", 32.0, 40.0, 0, {
    "2": "VSYS", "3": "GND", "4": "BT_RX", "5": "BT_TX"}))
P.append(("gps", "U2", "PA1010D_Mini_GPS", 54.3, 13.7, 0, {
    "1": "+3V3", "3": "GND", "4": "I2C_SCL", "5": "I2C_SDA"}))
P.append(("imu", "U3", "BNO085_IMU", 54.3, 39.33, 0, {
    "1": "+3V3", "3": "GND", "4": "I2C_SCL", "5": "I2C_SDA"}))
P.append(("sd", "U4", "MicroSD_Breakout", 13.7, 64.93, 180, {
    "1": "+3V3", "2": "GND", "3": "SD_SCK", "4": "SD_MISO", "5": "SD_MOSI", "6": "SD_CS", "9": "SD_DET"}))
P.append(("pb", "U5", "PowerBoost_1000C", 67.0 - 18.034, 64.93, 180, {
    "4": "PB_EN", "5": "GND", "7": "GND", "8": "+5V_BOOST"}))
P.append(("d41", "D1", "1N5817", 26.04, 43.3, 0, {"1": "VSYS", "2": "+5V_BOOST"}))
P.append(("j2", "J1", "PWR_SW", 25.6, 47.8, 0, {"1": "PB_EN", "2": "GND"}))
P.append(("led", "D2", "LED_GPS_STATUS", 35.8, 47.8, 0, {"1": "GND", "2": "LED_A"}))
P.append(("res", "R1", "330", 25.6, 51.2, 0, {"1": "STATUS_LED", "2": "LED_A"}))

# ---------------------------------------------------------------- write board
layers = '''  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )'''

def edge(x1, y1, x2, y2):
    return (f'  (gr_line (start {f(OX + x1)} {f(OY + y1)}) (end {f(OX + x2)} {f(OY + y2)}) '
            f'(stroke (width 0.1) (type default)) (layer "Edge.Cuts") (tstamp {u()}))')

def arc(cx, cy, a0):
    r = CORNER_R
    pts = []
    for a in (a0, a0 + 45, a0 + 90):
        t = math.radians(a)
        pts.append((OX + cx + r * math.cos(t), OY + cy + r * math.sin(t)))
    (sx, sy), (mx, my), (ex, ey) = pts
    return (f'  (gr_arc (start {f(sx)} {f(sy)}) (mid {f(mx)} {f(my)}) (end {f(ex)} {f(ey)}) '
            f'(stroke (width 0.1) (type default)) (layer "Edge.Cuts") (tstamp {u()}))')

def gtext(s, x, y, layer="F.SilkS", size=1.0, th=0.15, mirror=False, rot=0):
    j = " (justify mirror)" if mirror else ""
    rs = f" {f(rot)}" if rot else ""
    return (f'  (gr_text "{s}" (at {f(OX + x)} {f(OY + y)}{rs}) (layer "{layer}") (tstamp {u()})\n'
            f'    (effects (font (size {f(size)} {f(size)}) (thickness {f(th)})){j}))')

R = CORNER_R
out = []
out.append('(kicad_pcb (version 20221018) (generator pcbnew)')
out.append('  (general (thickness 1.6))')
out.append('  (paper "A4")')
out.append('  (title_block (title "ECEN 4013 Team 8 - Portable GPS/IMU Logger") (date "2026-12-01") (rev "A")'
           ' (company "Oklahoma State University"))')
out.append(layers)
out.append(f'''  (setup
    (pad_to_mask_clearance 0)
    (aux_axis_origin {f(OX)} {f(OY)})
    (grid_origin {f(OX)} {f(OY)})
    (pcbplotparams
      (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000)
      (disableapertmacros false) (usegerberextensions false) (usegerberattributes true)
      (usegerberadvancedattributes true) (creategerberjobfile true) (dashed_line_dash_ratio 12.000000)
      (dashed_line_gap_ratio 3.000000) (svgprecision 4) (plotframeref false) (viasonmask false) (mode 1)
      (useauxorigin false) (hpglpennumber 1) (hpglpenspeed 20) (hpglpendiameter 15.000000) (dxfpolygonmode true)
      (dxfimperialunits true) (dxfusepcbnewfont true) (psnegative false) (psa4output false) (plotreference true)
      (plotvalue true) (plotinvisibletext false) (sketchpadsonfab false) (subtractmaskfromsilk false)
      (outputformat 1) (mirror false) (drillshape 1) (scaleselection 1) (outputdirectory "")
    )
  )''')
for i, n in enumerate(NETS):
    out.append(f'  (net {i} "{n}")')

for key, ref, val, x, y, rot, nets in P:
    s = fps[key].sexpr(ref, val, (OX + x, OY + y), rot, nets)
    out.append("\n".join("  " + l for l in s.splitlines()))

# outline with rounded corners
out.append(edge(R, 0, W - R, 0))
out.append(edge(W, R, W, H - R))
out.append(edge(W - R, H, R, H))
out.append(edge(0, H - R, 0, R))
out.append(arc(R, R, 180))
out.append(arc(W - R, R, 270))
out.append(arc(W - R, H - R, 0))
out.append(arc(R, H - R, 90))

# board text
out.append(gtext("ECEN 4013 TEAM 8", 28.3, 24.0, "B.SilkS", 1.5, 0.22, True, 90))
out.append(gtext("PORTABLE GPS/IMU LOGGER", 31.6, 24.0, "B.SilkS", 1.1, 0.17, True, 90))
out.append(gtext("REV A  2026-12", 34.6, 24.0, "B.SilkS", 1.0, 0.15, True, 90))
out.append(')')

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, PROJ + ".kicad_pcb"), "w") as fh:
    fh.write("\n".join(out) + "\n")

# ---------------------------------------------------------------- footprint library
libdir = os.path.join(OUT, LIB + ".pretty")
os.makedirs(libdir, exist_ok=True)
for key, fp in fps.items():
    with open(os.path.join(libdir, fp.name + ".kicad_mod"), "w") as fh:
        fh.write(fp.sexpr("REF**", fp.name, lib_file=True) + "\n")
with open(os.path.join(OUT, "fp-lib-table"), "w") as fh:
    fh.write('(fp_lib_table\n  (version 7)\n'
             f'  (lib (name "{LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB}.pretty")(options "")(descr "Team 8 module footprints"))\n)\n')

# ---------------------------------------------------------------- project file (net classes)
power = ["GND", "+3V3", "VSYS", "+5V_BOOST"]
pro = {
    "board": {"design_settings": {"defaults": {}, "rules": {"min_clearance": 0.2, "min_track_width": 0.2,
                                                            "min_through_hole_diameter": 0.3}}},
    "meta": {"filename": PROJ + ".kicad_pro", "version": 1},
    "net_settings": {
        "classes": [
            {"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
             "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0,
             "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)",
             "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6, "bus_width": 12},
            {"name": "Power", "clearance": 0.2, "track_width": 0.6, "via_diameter": 0.8, "via_drill": 0.4,
             "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0,
             "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)",
             "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6, "bus_width": 12},
        ],
        "meta": {"version": 3},
        "net_colors": None,
        "netclass_assignments": None,
        "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in power],
    },
    "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
}
with open(os.path.join(OUT, PROJ + ".kicad_pro"), "w") as fh:
    json.dump(pro, fh, indent=2)

# connection table for the README / report
rows = []
for key, ref, val, x, y, rot, nets in P:
    if not nets:
        continue
    for num, net in sorted(nets.items(), key=lambda t: int(t[0])):
        func = next(p["func"] for p in fps[key].pads if p["num"] == num)
        rows.append((net, ref, num, func))
with open(os.path.join(OUT, "netlist_table.json"), "w") as fh:
    json.dump(rows, fh)
print("written", OUT)
