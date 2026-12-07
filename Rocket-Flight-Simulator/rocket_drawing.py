"""
rocket_drawing.py
─────────────────
Photorealistic 2-D and 3-D scene rendering + rocket geometry.

Techniques used:
  - Sky: per-pixel RGBA imshow gradient (zero banding)
  - Atmosphere: Rayleigh-style horizon glow via alpha-blended imshow strips
  - Sun: multi-ring radial glow built from layered transparent circles
  - Terrain: fractal brownian motion (fBm) via stacked octaves of cosine noise
  - Atmospheric haze: depth-dependent sky-colour overlay on mountain layers
  - Ground: multi-frequency noise texture rendered as imshow + grass blades
  - Clouds: soft radial-gradient blobs rendered as tiny RGBA imshow patches
  - 3-D ground: plot_surface with distance-shaded facecolors (correct depth sort)
  - Rocket: Lambertian shading on cylindrical body panels
"""

import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Polygon, Circle, Ellipse
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from config import ORANGE, WHITE, BG

# ── Rocket flame colours ──────────────────────────────────────────────────────
FLAME_INNER  = "#FFFDE7"
FLAME_MID    = "#FFB300"
FLAME_OUTER  = "#F44336"
EXHAUST_DARK = "#606060"


# ══════════════════════════════════════════════════════════════════════════════
#  COLOUR HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))


def _lerp(a, b, t):
    """Linear interpolate between two RGB tuples."""
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rgb_img(r, g, b, a=1.0, rows=4, cols=4):
    """Return a tiny solid-colour RGBA image array."""
    img = np.zeros((rows, cols, 4), dtype=np.float32)
    img[..., 0] = r;  img[..., 1] = g
    img[..., 2] = b;  img[..., 3] = a
    return img


# ══════════════════════════════════════════════════════════════════════════════
#  FRACTAL BROWNIAN MOTION  (1-D, seeded)
# ══════════════════════════════════════════════════════════════════════════════

def _fbm(x, seed=0, octaves=6, lacunarity=2.0, gain=0.5):
    """
    Fractal brownian motion over x ∈ [0,1].
    Returns values roughly in [0, 1].
    """
    rng  = np.random.default_rng(seed)
    out  = np.zeros_like(x, dtype=float)
    amp  = 0.5;  freq = 1.0;  total = 0.0
    for _ in range(octaves):
        n_knots = max(4, int(freq * 12))
        knots   = rng.uniform(0, 1, n_knots + 3)
        xi      = x * freq * (n_knots - 1)
        xi_i    = np.floor(xi).astype(int) % n_knots
        xi_f    = xi - np.floor(xi)
        # smooth-step interpolation (S-curve, not linear)
        t       = xi_f * xi_f * (3 - 2 * xi_f)
        v0      = knots[xi_i];      v1 = knots[xi_i + 1]
        out    += amp * (v0 + (v1 - v0) * t)
        total  += amp
        amp    *= gain
        freq   *= lacunarity
    return out / total


# ══════════════════════════════════════════════════════════════════════════════
#  CLOUD BLOB  (soft radial gradient rendered as imshow patch)
# ══════════════════════════════════════════════════════════════════════════════

def _cloud_blob_img(size=64):
    """
    RGBA image of a single cloud puff — bright white centre fading to
    translucent grey at the edge, with a darker flat base.
    """
    img = np.zeros((size, size, 4), dtype=np.float32)
    cx  = size / 2;  cy = size * 0.45   # centre slightly above mid
    for row in range(size):
        for col in range(size):
            dx  = (col - cx) / (size * 0.48)
            dy  = (row - cy) / (size * 0.38)
            r2  = dx*dx + dy*dy
            if r2 >= 1.0:
                continue
            # Radial brightness: Gaussian-ish falloff
            t      = 1.0 - r2
            bright = t ** 1.6
            # Shade bottom darker (simulate self-shadow)
            shade  = 1.0 - 0.35 * max(0, (row - cy) / (size * 0.38))
            lum    = bright * shade
            alpha  = min(1.0, bright * 1.3)
            # Colour: grey-blue at edges, white at core
            rgb    = _lerp((0.72, 0.78, 0.85), (1.0, 1.0, 1.0), bright ** 0.5)
            img[row, col, 0] = rgb[0] * lum + (1 - lum) * rgb[0]
            img[row, col, 1] = rgb[1]
            img[row, col, 2] = rgb[2]
            img[row, col, 0] = rgb[0]
            img[row, col, 1] = rgb[1]
            img[row, col, 2] = rgb[2]
            img[row, col, 3] = alpha * 0.88
    return img


_BLOB = _cloud_blob_img(96)   # shared, computed once


def _draw_cloud(ax, cx, cy, w, h, zorder=12):
    """Render one cloud as overlapping soft blob patches."""
    artists = []
    im = ax.imshow(
        _BLOB,
        extent=[cx - w/2, cx + w/2, cy - h*0.55, cy + h*0.55],
        origin="upper", aspect="auto", zorder=zorder,
        interpolation="bilinear",
    )
    artists.append(im)
    # Second offset blob for depth/volume
    im2 = ax.imshow(
        _BLOB,
        extent=[cx - w*0.25, cx + w*0.75, cy - h*0.35, cy + h*0.55],
        origin="upper", aspect="auto", zorder=zorder,
        interpolation="bilinear", alpha=0.65,
    )
    artists.append(im2)
    return artists


# ══════════════════════════════════════════════════════════════════════════════
#  SKY GRADIENT IMAGE
# ══════════════════════════════════════════════════════════════════════════════

# Colour stops: list of (altitude_fraction, RGB) from zenith to horizon
_SKY_STOPS = [
    (0.00, (0.04, 0.08, 0.20)),   # zenith — deep blue-navy
    (0.20, (0.05, 0.18, 0.45)),   # upper blue
    (0.45, (0.10, 0.38, 0.72)),   # mid blue
    (0.70, (0.28, 0.60, 0.86)),   # lower blue
    (0.88, (0.60, 0.80, 0.92)),   # near horizon pale blue
    (0.95, (0.86, 0.88, 0.80)),   # horizon haze — warm grey
    (1.00, (0.97, 0.85, 0.65)),   # very bottom — warm peach
]


def _sky_colour(t):
    """Sky RGB at fractional distance from zenith (0) to horizon (1)."""
    for i in range(len(_SKY_STOPS) - 1):
        t0, c0 = _SKY_STOPS[i]
        t1, c1 = _SKY_STOPS[i + 1]
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0)
            return _lerp(c0, c1, f)
    return _SKY_STOPS[-1][1]


def _build_sky_img(H=512, W=4):
    """Build H×W RGBA sky image (zenith at top, horizon at bottom)."""
    img = np.zeros((H, W, 4), dtype=np.float32)
    for row in range(H):
        t          = row / (H - 1)          # 0=zenith top, 1=horizon bottom
        r, g, b    = _sky_colour(t)
        img[row, :] = (r, g, b, 1.0)
    return img


_SKY_IMG = _build_sky_img(512)


# ══════════════════════════════════════════════════════════════════════════════
#  GROUND TEXTURE IMAGE  (noise-based)
# ══════════════════════════════════════════════════════════════════════════════

def _build_ground_img(W=256, H=32, seed=5):
    """
    Horizontal strip of ground texture using fBm noise to vary the
    green hue across the width.
    """
    img = np.zeros((H, W, 4), dtype=np.float32)
    x   = np.linspace(0, 1, W)
    # Base colour varies across width
    noise_h = _fbm(x, seed=seed,   octaves=5, lacunarity=2.1, gain=0.52)
    noise_v = _fbm(x, seed=seed+1, octaves=3, lacunarity=2.0, gain=0.50)
    for col in range(W):
        for row in range(H):
            vert_t = row / (H - 1)      # 0=top of ground, 1=bottom
            n_h    = noise_h[col]
            # Green hue variation
            g_base = 0.35 + 0.15 * n_h
            r_base = 0.12 + 0.06 * n_h
            b_base = 0.05
            # Darken toward bottom (sub-surface)
            dark   = 1.0 - 0.45 * vert_t
            img[row, col] = (r_base*dark, g_base*dark, b_base*dark, 1.0)
    return img


_GND_IMG = _build_ground_img(256, 48)


# ══════════════════════════════════════════════════════════════════════════════
#  2-D SCENE
# ══════════════════════════════════════════════════════════════════════════════

def draw_scene_2d(ax, x_range, y_range, frame_idx=0):
    """
    Render a photorealistic 2-D scene.
    Returns list of Artists to remove next frame.
    """
    artists = []
    xmin, xmax = x_range
    ymin, ymax = y_range
    W       = xmax - xmin
    H       = ymax - ymin
    ground  = 0.0          # data-space y of the ground surface
    sky_top = ymax
    sky_bot = ground

    # ── 1. Sky (per-pixel gradient via imshow) ────────────────────────────────
    im_sky = ax.imshow(
        _SKY_IMG,
        extent=[xmin, xmax, sky_bot, sky_top],
        origin="upper",         # row 0 = zenith (top of extent = sky_top)
        aspect="auto",
        zorder=0,
        interpolation="bilinear",
    )
    artists.append(im_sky)

    # ── 2. Sun disc + corona ──────────────────────────────────────────────────
    sun_x = xmin + W * 0.74
    sun_y = ground + (sky_top - sky_bot) * 0.70
    sun_r = (sky_top - sky_bot) * 0.032

    # Corona rings (alpha falls off with radius)
    for r_mult, alpha in [(8.0, 0.03), (5.5, 0.06), (3.8, 0.10),
                          (2.6, 0.16), (1.8, 0.25), (1.3, 0.40)]:
        glow_rgb = _lerp((0.98, 0.90, 0.60), (1.0, 0.98, 0.85), 1/r_mult)
        c = Circle((sun_x, sun_y), sun_r * r_mult,
                   facecolor=glow_rgb, edgecolor="none",
                   zorder=1, alpha=alpha)
        ax.add_patch(c); artists.append(c)

    # Sun disc — radial gradient via concentric circles
    for rf, col, a in [
        (1.00, (1.00, 0.97, 0.80), 1.0),
        (0.75, (1.00, 0.92, 0.60), 1.0),
        (0.45, (1.00, 0.85, 0.40), 1.0),
        (0.18, (1.00, 0.95, 0.75), 1.0),
    ]:
        c = Circle((sun_x, sun_y), sun_r * rf,
                   facecolor=col, edgecolor="none", zorder=2, alpha=a)
        ax.add_patch(c); artists.append(c)

    # ── 3. Fractal mountain ridges (3 depth layers) ───────────────────────────
    x_norm = np.linspace(0, 1, 180)
    sky_h  = sky_top - sky_bot

    layers = [
        # (fBm seed, height fraction of sky, haze strength, base_rgb, zorder)
        (11, 0.34, 0.70, (0.42, 0.50, 0.62), 3),   # far — most blue/hazy
        (23, 0.25, 0.45, (0.28, 0.36, 0.46), 4),   # mid
        (37, 0.18, 0.18, (0.18, 0.24, 0.30), 5),   # near — darkest, sharpest
    ]
    for seed, h_frac, haze, base_rgb, z in layers:
        heights = _fbm(x_norm, seed=seed, octaves=7, lacunarity=1.9, gain=0.55)
        # Ridge y values in data coords
        ridge_y = ground + heights * sky_h * h_frac

        xs_full = [xmin] + list(xmin + x_norm * W) + [xmax, xmin]
        ys_full = [ground] + list(ridge_y) + [ground, ground]

        # Mountain fill — blend base_rgb toward sky colour at top (haze)
        horizon_sky = _sky_colour(1.0 - h_frac)   # sky colour at that altitude
        fill_rgb    = _lerp(base_rgb, horizon_sky, haze * 0.6)
        p = Polygon(list(zip(xs_full, ys_full)), closed=True,
                    facecolor=fill_rgb, edgecolor="none", zorder=z)
        ax.add_patch(p); artists.append(p)

        # Atmospheric haze overlay — tinted sky colour washed over the mountain
        haze_img = np.zeros((4, 4, 4), dtype=np.float32)
        hr, hg, hb = horizon_sky
        haze_img[..., :3] = (hr, hg, hb)
        haze_img[..., 3]  = haze * 0.55
        hi = ax.imshow(
            haze_img,
            extent=[xmin, xmax, ground, ground + sky_h * h_frac * 1.1],
            origin="lower", aspect="auto", zorder=z,
            interpolation="bilinear",
        )
        artists.append(hi)

        # Snow on highest peaks (nearest layer only)
        if seed == 37:
            peak_thresh = np.percentile(ridge_y, 82)
            for xi_n, ry in zip(x_norm, ridge_y):
                if ry > peak_thresh:
                    px    = xmin + xi_n * W
                    cap_w = W * 0.006
                    cap_h = sky_h * 0.006
                    cap   = Ellipse((px, ry + cap_h * 0.3),
                                    cap_w * 2.2, cap_h,
                                    facecolor=(0.96, 0.97, 1.0),
                                    edgecolor="none", zorder=z + 1, alpha=0.85)
                    ax.add_patch(cap); artists.append(cap)

    # ── 4. Ground surface ─────────────────────────────────────────────────────
    gnd_h = H * 0.055

    # Sub-surface dark band
    sub = mpatches.Rectangle((xmin, ground - H * 0.11), W, H * 0.11,
                              facecolor=(0.08, 0.12, 0.05),
                              edgecolor="none", zorder=6)
    ax.add_patch(sub); artists.append(sub)

    # Ground noise texture
    gi = ax.imshow(
        _GND_IMG,
        extent=[xmin, xmax, ground, ground + gnd_h],
        origin="upper", aspect="auto", zorder=7,
        interpolation="bilinear",
    )
    artists.append(gi)

    # Grass blade strokes
    rng_g = np.random.default_rng(77)
    for _ in range(80):
        bx  = rng_g.uniform(xmin + 0.005 * W, xmax - 0.005 * W)
        bh  = H * rng_g.uniform(0.010, 0.026)
        bw  = W * rng_g.uniform(0.002, 0.006)
        hue = rng_g.uniform(0.0, 1.0)
        col = _lerp((0.22, 0.48, 0.12), (0.40, 0.65, 0.18), hue)
        r   = mpatches.Rectangle((bx - bw/2, ground), bw, bh,
                                  facecolor=col, edgecolor="none",
                                  zorder=8, alpha=rng_g.uniform(0.55, 0.90))
        ax.add_patch(r); artists.append(r)

    # ── 5. Launch pad ─────────────────────────────────────────────────────────
    pw, ph = W * 0.022, H * 0.016
    pad = mpatches.Rectangle((-pw/2, ground), pw, ph,
                             facecolor=(0.34, 0.42, 0.46),
                             edgecolor=(0.52, 0.62, 0.66),
                             linewidth=0.8, zorder=9)
    ax.add_patch(pad); artists.append(pad)
    # Truss legs
    for sign in [-1, 1]:
        lx = sign * pw * 0.38
        leg = Polygon([
            [lx - pw*0.04, ground],
            [lx + pw*0.04, ground],
            [lx*1.5 + pw*0.04, ground - ph*0.7],
            [lx*1.5 - pw*0.04, ground - ph*0.7],
        ], closed=True,
           facecolor=(0.24, 0.30, 0.34), edgecolor="none", zorder=8)
        ax.add_patch(leg); artists.append(leg)

    # ── 6. Volumetric clouds ──────────────────────────────────────────────────
    # Slow rightward drift across frames
    drift = (frame_idx * 0.00010 * W) % W

    cloud_specs = [
        # (rel_x, rel_y_of_sky, width_frac, height_frac)
        (0.10, 0.52, 0.18, 0.10),
        (0.30, 0.63, 0.24, 0.13),
        (0.55, 0.48, 0.15, 0.09),
        (0.72, 0.68, 0.20, 0.12),
        (0.88, 0.56, 0.13, 0.08),
    ]
    for rx, ry, rw, rh in cloud_specs:
        cx_ = xmin + ((rx * W + drift) % W)
        cy_ = ground + ry * sky_h
        cw  = rw * W
        ch  = rh * sky_h
        new = _draw_cloud(ax, cx_, cy_, cw, ch, zorder=12)
        artists.extend(new)

    return artists


# ══════════════════════════════════════════════════════════════════════════════
#  2-D ROCKET MODEL
# ══════════════════════════════════════════════════════════════════════════════

def _rocket_parts_2d(cx, cy, heading_angle, scale):
    L = scale;  W = L * 0.15
    body  = np.array([[-W/2,-L*0.42],[W/2,-L*0.42],[W/2,L*0.28],[-W/2,L*0.28]])
    nose  = np.array([[-W/2,L*0.28],[W/2,L*0.28],[0,L*0.60]])
    lfin  = np.array([[-W/2,-L*0.42],[-W*1.35,-L*0.62],[-W/2,-L*0.16]])
    rfin  = np.array([[W/2,-L*0.42],[W*1.35,-L*0.62],[W/2,-L*0.16]])
    wr    = W * 0.23
    win   = np.array([[-wr,L*0.09],[wr,L*0.09],[wr,L*0.09+wr*1.9],[-wr,L*0.09+wr*1.9]])
    raw    = [body, nose, lfin, rfin, win]
    colors = [(0.85,0.90,0.95), (0.95,0.45,0.10), (0.45,0.70,0.20),
              (0.45,0.70,0.20), (0.50,0.85,1.00)]
    theta = heading_angle - math.pi / 2
    c, s  = math.cos(theta), math.sin(theta)
    R     = np.array([[c, -s], [s, c]])
    out   = []
    for verts, col in zip(raw, colors):
        rot = (R @ verts.T).T
        rot[:, 0] += cx;  rot[:, 1] += cy
        out.append((rot, col))
    return out


def _exhaust_2d(cx, cy, tail_angle, scale, frame_idx):
    items   = []
    flicker = 0.88 + 0.12 * math.sin(frame_idx * 1.4)
    layers  = [
        ((1.00, 0.99, 0.92), 0.18, 0.95, 0.17 * flicker),
        ((1.00, 0.70, 0.10), 0.30, 0.82, 0.29 * flicker),
        ((0.96, 0.26, 0.21), 0.50, 0.52, 0.44 * flicker),
    ]
    for col, length_frac, alpha, width_frac in layers:
        n   = 16
        pts = []
        for i in range(n):
            ang = (i / n) * 2 * math.pi
            r   = scale * width_frac * (0.055 + 0.035 * math.cos(ang))
            pts.append([r * math.cos(ang), r * math.sin(ang)])
        pts = np.array(pts)
        pts[:, 1] += scale * length_frac * 0.52
        c_t, s_t = math.cos(tail_angle - math.pi/2), math.sin(tail_angle - math.pi/2)
        Rot = np.array([[c_t, -s_t], [s_t, c_t]])
        pts = (Rot @ pts.T).T
        pts[:, 0] += cx;  pts[:, 1] += cy
        items.append(("poly", pts, col, alpha, 9))

    # Smoke puffs
    rng = np.random.default_rng(frame_idx % 400)
    c_t, s_t = math.cos(tail_angle - math.pi/2), math.sin(tail_angle - math.pi/2)
    for pi in range(7):
        age    = (pi + frame_idx * 0.22) % 7
        offset = scale * (0.58 + age * 0.25)
        spread = scale * 0.04 * rng.uniform(0.3, 1.7)
        sx     = cx + (c_t * spread - s_t * (-offset))
        sy     = cy + (s_t * spread + c_t * (-offset))
        r      = scale * (0.045 + 0.020 * age)
        a      = max(0.0, 0.30 - age * 0.04)
        grey   = 0.50 + 0.10 * rng.uniform(0, 1)
        items.append(("circle", (sx, sy, r), (grey, grey, grey), a, 8))
    return items


def draw_rocket_2d(ax, cx, cy, heading_angle, scale, thrust_on=True, frame_idx=0):
    """Draw rocket onto ax. Returns list of Artists."""
    artists = []

    # Exhaust behind body
    if thrust_on:
        tail = heading_angle + math.pi
        for kind, data, col, alpha, zorder in _exhaust_2d(cx, cy, tail, scale, frame_idx):
            if kind == "poly":
                p = Polygon(data, closed=True, facecolor=col, edgecolor="none",
                            alpha=alpha, zorder=zorder)
                ax.add_patch(p); artists.append(p)
            else:
                sx, sy, r = data
                p = Circle((sx, sy), r, facecolor=col, edgecolor="none",
                           alpha=alpha, zorder=zorder)
                ax.add_patch(p); artists.append(p)

    # Body parts
    for verts, col in _rocket_parts_2d(cx, cy, heading_angle, scale):
        p = Polygon(verts, closed=True, facecolor=col,
                    edgecolor=(0.10, 0.16, 0.22), linewidth=0.5, zorder=10)
        ax.add_patch(p); artists.append(p)

    # Specular highlight on cylinder body
    L = scale;  W = L * 0.15
    theta   = heading_angle - math.pi / 2
    c_h, s_h = math.cos(theta), math.sin(theta)
    R = np.array([[c_h, -s_h], [s_h, c_h]])
    shine_l = np.array([[-W*0.06, -L*0.32], [W*0.02, -L*0.32],
                         [W*0.02,  L*0.20],  [-W*0.06, L*0.20]])
    shine   = (R @ shine_l.T).T
    shine[:, 0] += cx;  shine[:, 1] += cy
    sp = Polygon(shine, closed=True, facecolor="white",
                 edgecolor="none", zorder=11, alpha=0.16)
    ax.add_patch(sp); artists.append(sp)
    return artists


# ══════════════════════════════════════════════════════════════════════════════
#  3-D SCENE
# ══════════════════════════════════════════════════════════════════════════════

def draw_scene_3d(ax, x_range, z_range, y_max, frame_idx=0):
    """
    3-D scene with plot_surface ground (correct depth sort) and cloud discs.
    Caller sets ax.set_facecolor() for sky before calling this.
    """
    artists = []
    xmin, xmax = x_range;  zmin, zmax = z_range
    Wx = xmax - xmin;  Wz = zmax - zmin

    # ── Grass ground surface ──────────────────────────────────────────────────
    n = 28
    Xg, Zg = np.meshgrid(np.linspace(xmin, xmax, n),
                          np.linspace(zmin, zmax, n))
    Yg = np.zeros_like(Xg)

    # fBm-based colour variation + distance darkening
    x_n = np.linspace(0, 1, n);  z_n = np.linspace(0, 1, n)
    noise_x = _fbm(x_n, seed=3, octaves=5, gain=0.5)
    noise_z = _fbm(z_n, seed=7, octaves=5, gain=0.5)
    max_d   = math.sqrt((Wx/2)**2 + (Wz/2)**2)

    fc = np.zeros((n, n, 4), dtype=np.float32)
    for i in range(n):
        for j in range(n):
            cx_ = Xg[i, j];  cz_ = Zg[i, j]
            dist   = math.sqrt(cx_**2 + cz_**2)
            bright = max(0.30, 1.0 - 0.58 * dist / max(max_d, 1))
            nval   = 0.5 * noise_x[j] + 0.5 * noise_z[i]
            g_val  = (0.30 + 0.15 * nval) * bright
            r_val  = (0.10 + 0.06 * nval) * bright
            b_val  = 0.04 * bright
            fc[i, j] = (r_val, g_val, b_val, 1.0)

    surf = ax.plot_surface(Xg, Zg, Yg, facecolors=fc,
                           rstride=1, cstride=1,
                           linewidth=0, antialiased=True,
                           shade=False, zorder=1)
    artists.append(surf)

    # ── Volumetric cloud puffs ────────────────────────────────────────────────
    drift    = (frame_idx * 0.00016 * Wx) % (Wx * 0.5)
    c_defs   = [
        (0.20, 0.68, 0.32, 0.38, 5),
        (0.55, 0.60, 0.18, 0.26, 4),
        (0.80, 0.74, 0.25, 0.30, 5),
    ]
    n_e = 14
    for rx, ry, rz, rw, n_p in c_defs:
        bx = xmin + ((rx * Wx + drift) % Wx)
        by = y_max * ry
        bz = zmin + rz * Wz
        cw = rw * Wx;  cd = Wz * 0.08

        for pi in range(n_p):
            t_p  = pi / max(n_p - 1, 1)
            px   = bx + (t_p - 0.5) * cw * 0.62
            pz   = bz + math.sin(t_p * math.pi) * cd * 0.28
            r_xy = cw * (0.18 + 0.09 * math.sin(t_p * math.pi))
            r_z  = cd * 0.40
            angs = np.linspace(0, 2 * math.pi, n_e, endpoint=False)

            for dy_, rs, a, col in [
                (-y_max * 0.006, 0.85, 0.22, (0.62, 0.70, 0.78)),   # shadow base
                (0,              1.00, 0.45, (0.82, 0.88, 0.93)),   # mid
                ( y_max * 0.008, 0.70, 0.58, (0.94, 0.96, 1.00)),   # bright top
            ]:
                rx_ = r_xy * rs;  rz_ = r_z * rs
                cy_ = by + dy_
                rim = [[px + rx_*math.cos(a), cy_, pz + rz_*math.sin(a)]
                       for a in angs]
                thick = y_max * 0.004
                for i in range(n_e):
                    q = [rim[i], rim[(i+1)%n_e],
                         [rim[(i+1)%n_e][0], cy_+thick, rim[(i+1)%n_e][2]],
                         [rim[i][0],          cy_+thick, rim[i][2]]]
                    pc = Poly3DCollection([q], facecolor=col,
                                          edgecolor="none", alpha=a,
                                          zsort='average')
                    ax.add_collection3d(pc); artists.append(pc)

    # ── Launch pad ────────────────────────────────────────────────────────────
    ps     = Wx * 0.018
    pad_X, pad_Z = np.meshgrid([-ps, ps], [-ps, ps])
    pad_Y  = np.zeros_like(pad_X)
    pad_s  = ax.plot_surface(pad_X, pad_Z, pad_Y,
                              color=(0.27, 0.34, 0.38),
                              linewidth=0, shade=False, zorder=2)
    artists.append(pad_s)
    return artists


# ══════════════════════════════════════════════════════════════════════════════
#  3-D ROCKET MODEL  (Lambertian-shaded)
# ══════════════════════════════════════════════════════════════════════════════

def rocket_polys_3d(cx, cy, cz, velocity, scale):
    fwd = np.array(velocity, dtype=float)
    mag = np.linalg.norm(fwd)
    fwd = fwd / mag if mag > 1e-8 else np.array([0., 1., 0.])
    hint  = np.array([0., 1., 0.]) if abs(fwd[1]) < 0.9 else np.array([1., 0., 0.])
    right = np.cross(fwd, hint);  right /= np.linalg.norm(right)
    up_ax = np.cross(right, fwd)
    O = np.array([cx, cy, cz])
    R = scale * 0.08;  n = 14

    def pt(f, rc, rs):
        return O + f*fwd + R*rc*right + R*rs*up_ax

    angs  = [2*math.pi*i/n for i in range(n)]
    polys = []

    # Body — Lambertian lighting from upper-right
    sun = np.array([0.6, 0.8, 0.4]);  sun /= np.linalg.norm(sun)
    for i in range(n):
        a0, a1  = angs[i], angs[(i+1)%n]
        mid_a   = (a0 + a1) / 2
        # Face normal in body's local frame
        n_local = math.cos(mid_a) * right + math.sin(mid_a) * up_ax
        diff    = max(0.15, float(np.dot(n_local, sun)))
        grey    = 0.62 + 0.30 * diff
        col     = (grey * 0.88, grey * 0.91, grey * 0.96)
        verts   = [pt(-scale*0.42, math.cos(a0), math.sin(a0)),
                   pt( scale*0.28, math.cos(a0), math.sin(a0)),
                   pt( scale*0.28, math.cos(a1), math.sin(a1)),
                   pt(-scale*0.42, math.cos(a1), math.sin(a1))]
        polys.append((np.array(verts), col))

    # Nose cone — orange with shading
    tip = pt(scale*0.62, 0, 0)
    for i in range(n):
        a0, a1  = angs[i], angs[(i+1)%n]
        mid_a   = (a0 + a1) / 2
        n_local = math.cos(mid_a) * right + math.sin(mid_a) * up_ax
        diff    = max(0.20, float(np.dot(n_local, sun)))
        col     = (min(1.0, 0.95*diff+0.05), min(1.0, 0.42*diff), 0.06)
        polys.append((np.array([pt(scale*0.28, math.cos(a0), math.sin(a0)),
                                 pt(scale*0.28, math.cos(a1), math.sin(a1)),
                                 tip]), col))

    # Fins
    for fa in [0, math.pi/2, math.pi, 3*math.pi/2]:
        fc, fs = math.cos(fa), math.sin(fa)
        polys.append((np.array([pt(-scale*0.42, fc*1.0, fs*1.0),
                                 pt(-scale*0.08, fc*1.0, fs*1.0),
                                 pt(-scale*0.42, fc*2.5, fs*2.5)]),
                      (0.32, 0.58, 0.14)))

    # Nozzle bell
    nz_tip = pt(-scale*0.56, 0, 0)
    for i in range(n):
        a0, a1 = angs[i], angs[(i+1)%n]
        polys.append((np.array([pt(-scale*0.42, math.cos(a0)*0.68, math.sin(a0)*0.68),
                                 pt(-scale*0.42, math.cos(a1)*0.68, math.sin(a1)*0.68),
                                 nz_tip]),
                      (0.20, 0.26, 0.30)))
    return polys


def flame_polys_3d(cx, cy, cz, velocity, scale, frame_idx=0):
    fwd = np.array(velocity, dtype=float)
    mag = np.linalg.norm(fwd)
    fwd = fwd / mag if mag > 1e-8 else np.array([0., 1., 0.])
    tail   = -fwd
    O      = np.array([cx, cy, cz])
    hint   = np.array([0., 1., 0.]) if abs(tail[1]) < 0.9 else np.array([1., 0., 0.])
    right  = np.cross(tail, hint);  right /= np.linalg.norm(right)
    up_ax  = np.cross(right, tail)
    flicker = 0.90 + 0.10 * math.sin(frame_idx * 1.3)
    n = 14
    layers  = [
        (scale*0.40, scale*0.13*flicker, (1.00, 0.99, 0.90), 0.96),
        (scale*0.62, scale*0.10*flicker, (1.00, 0.70, 0.10), 0.78),
        (scale*0.90, scale*0.07*flicker, (0.96, 0.26, 0.21), 0.50),
    ]
    polys = []
    for length, r_base, col, alpha in layers:
        base = O + tail * scale * 0.46
        tip  = O + tail * length
        rim  = [base + r_base * (math.cos(a)*right + math.sin(a)*up_ax)
                for a in [2*math.pi*i/n for i in range(n)]]
        for i in range(n):
            polys.append((np.array([rim[i], rim[(i+1)%n], tip]), col, alpha))
    return polys


def add_rocket_3d(ax, cx, cy, cz, velocity, scale, thrust_on, poly_colls, frame_idx=0):
    for verts, col in rocket_polys_3d(cx, cy, cz, velocity, scale):
        pc = Poly3DCollection([verts], facecolor=col,
                              edgecolor=(0.06, 0.10, 0.16, 0.5),
                              linewidth=0.18, alpha=0.97)
        ax.add_collection3d(pc); poly_colls.append(pc)
    if thrust_on:
        for verts, col, alpha in flame_polys_3d(cx, cy, cz, velocity, scale, frame_idx):
            pc = Poly3DCollection([verts], facecolor=col, edgecolor="none", alpha=alpha)
            ax.add_collection3d(pc); poly_colls.append(pc)
