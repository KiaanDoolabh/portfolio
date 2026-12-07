#!/usr/bin/env python3
"""Build footprint-aligned STEP models for the Team 8 board.

Each model is placed in its footprint's frame (origin = footprint origin, +Y = toward the top of
the footprint, z = 0 at the main board's top surface), so KiCad needs no offset or rotation.
Modules sit on their 2.54 mm male-header spacers, soldered straight into the main board.
"""
import sys, os
import cadquery as cq

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

SPACER = 2.54            # header plastic between main board and module
PCB_T = 1.6              # main board thickness (pins poke out below)
BLACK = cq.Color(0.08, 0.08, 0.09)
BLUE = cq.Color(0.10, 0.22, 0.55)
GREEN = cq.Color(0.05, 0.40, 0.18)
PLASTIC = cq.Color(0.10, 0.10, 0.10)
GOLD = cq.Color(0.85, 0.70, 0.30)
SILVER = cq.Color(0.75, 0.75, 0.78)
CHIP = cq.Color(0.15, 0.15, 0.15)


def header(assy, name, xs, y, top_z, plastic_z0=0.0, plastic_h=SPACER):
    """Straight male header: plastic spacer + square pins through the main board."""
    n = len(xs)
    x0, x1 = min(xs) - 1.27, max(xs) + 1.27
    body = cq.Workplace("XY") if False else None
    plastic = (cq.Workplane("XY").box(x1 - x0, 2.5, plastic_h, centered=(False, True, False))
               .translate((x0, y, plastic_z0)))
    assy.add(plastic, name=f"{name}_plastic", color=PLASTIC)
    pins = None
    zb = -PCB_T - 1.5
    for x in xs:
        p = cq.Workplane("XY").box(0.64, 0.64, top_z - zb, centered=(True, True, False)).translate((x, y, zb))
        pins = p if pins is None else pins.union(p)
    assy.add(pins, name=f"{name}_pins", color=GOLD)


SOCKET_H = 8.5           # standard 0.1in female socket header height
MOD_Z = SOCKET_H + SPACER  # module PCB bottom: socket + the module's own male-header plastic


def socketed(assy, name, pts, top_z):
    """Female socket header soldered to the main board + the module's male header plugged into it.
    pts: pin centres in model coords (x, y-up). Rows can run along X or Y."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = min(xs) - 1.27, max(xs) + 1.27
    y0, y1 = min(ys) - 1.27, max(ys) + 1.27
    sock = cq.Workplane("XY").box(x1 - x0, y1 - y0, SOCKET_H, centered=False).translate((x0, y0, 0))
    for (x, y) in pts:
        sock = sock.cut(cq.Workplane("XY").box(1.0, 1.0, 2.0, centered=(True, True, False)).translate((x, y, SOCKET_H - 2.0)))
    assy.add(sock, name=f"{name}_socket", color=PLASTIC)
    tails = None
    for (x, y) in pts:
        t = cq.Workplane("XY").box(0.64, 0.64, PCB_T + 1.5 + 1.0, centered=(True, True, False)).translate((x, y, -PCB_T - 1.5))
        tails = t if tails is None else tails.union(t)
    assy.add(tails, name=f"{name}_socket_tails", color=GOLD)
    plastic = cq.Workplane("XY").box(x1 - x0, y1 - y0, SPACER, centered=False).translate((x0, y0, SOCKET_H))
    assy.add(plastic, name=f"{name}_male_plastic", color=PLASTIC)
    pins = None
    for (x, y) in pts:
        p = cq.Workplane("XY").box(0.64, 0.64, top_z - (SOCKET_H - 2.0), centered=(True, True, False)).translate((x, y, SOCKET_H - 2.0))
        pins = p if pins is None else pins.union(p)
    assy.add(pins, name=f"{name}_male_pins", color=GOLD)


def adafruit(src, name, w, h, board_color, rows, drop=()):
    """rows: list of (xs, y) in footprint coords (KiCad y-down), converted to model y-up."""
    sub = cq.Assembly.importStep(os.path.join(SRC, src))
    keep = cq.Assembly(name=name + "_module")
    for child in sub.children:
        if any(d in child.name for d in drop):
            continue
        keep.add(child, name=child.name, loc=child.loc)
    for nm, c in keep.traverse():
        if nm.split("/")[-1].lower().startswith("board"):
            c.color = board_color
    top = cq.Assembly(name=name)
    top.add(keep, name="module", loc=cq.Location((-w / 2, -h / 2, MOD_Z)))
    for i, (xs, y) in enumerate(rows):
        socketed(top, f"hdr{i}", [(x, -y) for x in xs], MOD_Z + 1.57 + 1.2)
    path = os.path.join(OUT, name + ".step")
    top.export(path)
    print("wrote", path, [c.name for c in keep.children][:6])


x6 = [-6.35, -3.81, -1.27, 1.27, 3.81, 6.35]
adafruit("gps.step", "Adafruit_PA1010D_MiniGPS_4415", 25.4, 25.4, BLACK,
         [(x6, 10.16), (x6, -10.16)], drop=("CR1220", "B1"))
adafruit("imu.step", "Adafruit_BNO085_4754", 25.4, 22.86, BLACK, [(x6, 8.89), (x6, -8.89)])
adafruit("sd.step", "Adafruit_MicroSD_SPI_SDIO_4682", 25.4, 22.86, BLACK,
         [([-10.16 + 2.54 * i for i in range(9)], 8.89)])
adafruit("pb.step", "Adafruit_PowerBoost_1000C_2465", 36.068, 22.86, BLUE,
         [([12.827 + 2.54 * i - 18.034 for i in range(8)], 10.16)])


# ---------------------------------------------------------------- Raspberry Pi Pico 2 (datasheet dims)
def pico():
    a = cq.Assembly(name="RPi_Pico2_TH")
    z0 = MOD_Z
    t = 1.0
    board = cq.Workplane("XY").box(21, 51, t, centered=(True, True, False)).translate((0, 0, z0))
    for hx in (-5.7, 5.7):
        for hy in (-23.5, 23.5):
            board = board.cut(cq.Workplane("XY").circle(1.05).extrude(5).translate((hx, hy, z0 - 1)))
    for i in range(20):                       # castellated pin holes
        for x in (-8.89, 8.89):
            board = board.cut(cq.Workplane("XY").circle(0.5).extrude(5).translate((x, -24.13 + 2.54 * i, z0 - 1)))
    a.add(board, name="pcb", color=GREEN)
    top = z0 + t
    usb = cq.Workplane("XY").box(8.0, 5.6, 2.8, centered=(True, False, False)).translate((0, 25.5 + 1.3 - 5.6, top))
    a.add(usb, name="usb", color=SILVER)
    a.add(cq.Workplane("XY").box(7, 7, 0.9, centered=(True, True, False)).translate((0, 2.0, top)), name="rp2350", color=CHIP)
    a.add(cq.Workplane("XY").box(4, 3, 0.8, centered=(True, True, False)).translate((0, 13.5, top)), name="flash", color=CHIP)
    a.add(cq.Workplane("XY").box(3.5, 4.5, 1.6, centered=(True, True, False)).translate((-4.5, 17.0, top)), name="bootsel_base", color=SILVER)
    a.add(cq.Workplane("XY").circle(1.0).extrude(0.8).translate((-4.5, 17.0, top + 1.6)), name="bootsel_cap", color=cq.Color(0.95, 0.95, 0.95))
    a.add(cq.Workplane("XY").box(1.6, 0.8, 0.5, centered=(True, True, False)).translate((-6.5, 22.5, top)), name="led", color=cq.Color(0.2, 0.9, 0.2))
    a.add(cq.Workplane("XY").box(4.5, 4.5, 1.0, centered=(True, True, False)).translate((4.0, -12.0, top)), name="smps", color=CHIP)
    ys = [24.13 - 2.54 * i for i in range(20)]  # model y-up
    for side, x in (("L", -8.89), ("R", 8.89)):
        socketed(a, f"hdr{side}", [(x, y) for y in ys], top + 1.2)
    a.export(os.path.join(OUT, "RPi_Pico2_TH.step"))
    print("wrote pico")


# ---------------------------------------------------------------- OSEPP HC-06, flat on a right-angle header
def hc06():
    """OSEPP HC-06 standing upright in a vertical 1x6 socket (as on the breadboard).
    Carrier 17 x 37 mm (estimate), parts on the +Y face (toward the top of the board)."""
    a = cq.Assembly(name="OSEPP_HC06_BTM01_1x6")
    xs = [-6.35, -3.81, -1.27, 1.27, 3.81, 6.35]
    socketed(a, "hdr", [(x, 0) for x in xs], MOD_Z + 2.0)
    z0 = MOD_Z
    a.add(cq.Workplane("XY").box(17, 1.0, 37, centered=(True, True, False)).translate((0, 0, z0)), name="carrier", color=BLUE)
    a.add(cq.Workplane("XY").box(13, 2.0, 27, centered=(True, False, False)).translate((0, 0.5, z0 + 9.0)), name="hc06_core", color=GREEN)
    a.add(cq.Workplane("XY").box(11, 0.1, 7, centered=(True, False, False)).translate((0, 2.5, z0 + 28.5)), name="antenna_trace", color=GOLD)
    a.add(cq.Workplane("XY").box(5, 0.9, 5, centered=(True, False, True)).translate((0, 2.5, z0 + 18.0)), name="bc417", color=CHIP)
    a.add(cq.Workplane("XY").box(1.6, 0.5, 0.8, centered=(True, False, True)).translate((5.5, 0.5, z0 + 4.0)), name="led", color=cq.Color(0.9, 0.1, 0.1))
    a.export(os.path.join(OUT, "OSEPP_HC06_BTM01_1x6.step"))
    print("wrote hc06")


# ---------------------------------------------------------------- small through-hole parts
def leads(xs_y_pairs, z_top):
    w = None
    for (x, y) in xs_y_pairs:
        p = cq.Workplane("XY").circle(0.4).extrude(z_top + PCB_T + 1.5).translate((x, y, -PCB_T - 1.5))
        w = p if w is None else w.union(p)
    return w

def diode():
    a = cq.Assembly(name="D_DO-41_P10.16mm_Horizontal")
    r = 1.35
    body = cq.Workplane("YZ").circle(r).extrude(5.2).translate((2.48, 0, r + 0.2))
    a.add(body, name="body", color=CHIP)
    a.add(cq.Workplane("YZ").circle(r + 0.01).extrude(0.6).translate((3.0, 0, r + 0.2)), name="band", color=SILVER)
    lead = cq.Workplane("YZ").circle(0.4).extrude(10.16).translate((0, 0, r + 0.2))
    a.add(lead.union(leads([(0, 0), (10.16, 0)], r + 0.2)), name="leads", color=SILVER)
    a.export(os.path.join(OUT, "D_DO-41_P10.16mm_Horizontal.step"))

def led3():
    a = cq.Assembly(name="LED_D3.0mm")
    cx = 1.27
    flange = cq.Workplane("XY").circle(1.9).extrude(1.0).translate((cx, 0, 1.0))
    body = cq.Workplane("XY").circle(1.5).extrude(3.0).translate((cx, 0, 2.0))
    dome = cq.Workplane("XY").sphere(1.5).translate((cx, 0, 5.0))
    a.add(flange.union(body).union(dome), name="lens", color=cq.Color(0.2, 0.9, 0.3, 0.8))
    a.add(leads([(0, 0), (2.54, 0)], 1.0), name="leads", color=SILVER)
    a.export(os.path.join(OUT, "LED_D3.0mm.step"))

def resistor():
    a = cq.Assembly(name="R_Axial_P7.62mm_Horizontal")
    r = 1.15
    body = cq.Workplane("YZ").circle(r).extrude(6.0).translate((0.81, 0, r + 0.2))
    a.add(body, name="body", color=cq.Color(0.85, 0.75, 0.55))
    lead = cq.Workplane("YZ").circle(0.3).extrude(7.62).translate((0, 0, r + 0.2))
    a.add(lead.union(leads([(0, 0), (7.62, 0)], r + 0.2)), name="leads", color=SILVER)
    a.export(os.path.join(OUT, "R_Axial_P7.62mm_Horizontal.step"))

def hdr2():
    a = cq.Assembly(name="PinHeader_1x02_P2.54mm")
    header(a, "hdr", [0, 2.54], 0, SPACER + 6.0)
    a.export(os.path.join(OUT, "PinHeader_1x02_P2.54mm.step"))

pico(); hc06(); diode(); led3(); resistor(); hdr2()
print("done")
