"""
config.py
─────────
Shared constants: default simulation parameters and the UI color palette.
Import from here so every module uses the same values.
"""

# ── Default simulation parameters ────────────────────────────────────────────
DEFAULTS = {
    "m_total":   20.0,   # total mass including fuel  (kg)
    "m_fuel":     8.0,   # fuel mass                  (kg)
    "thrust":  2500.0,   # thrust force               (N)
    "burn_time":  5.0,   # engine burn duration       (s)
    "Cd":         0.5,   # drag coefficient
    "A":          0.01,  # cross-sectional area       (m²)
    "angle_el":  80.0,   # launch elevation angle     (deg)
    "angle_az":   0.0,   # launch azimuth angle       (deg, 3D heading)
    "v0":         0.0,   # initial speed at t=0       (m/s)
    "h":          0.01,  # time step                  (s)
    "drag":      True,   # enable air drag
    "mode_3d":  False,   # 3D plot / animation mode
    "save_fmt": "gif",   # animation save format
}

# ── Color palette (dark space theme) ─────────────────────────────────────────
BG     = "#0A0E1A"   # page background
BG2    = "#111827"   # slightly lighter surface
CARD   = "#1A2235"   # card / panel background
BORDER = "#1E3A5F"   # borders and grid lines
ORANGE = "#F97316"   # thrust / accent
BLUE   = "#38BDF8"   # coast / highlight
GREEN  = "#A3E635"   # landing / success
PURPLE = "#A855F7"   # Euler method
WHITE  = "#F1F5F9"   # primary text
MUTED  = "#94A3B8"   # secondary text / labels
