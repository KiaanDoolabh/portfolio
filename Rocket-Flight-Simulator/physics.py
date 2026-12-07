"""
physics.py
──────────
ODE derivatives, Euler / RK4 integrators, and the full two-phase simulation.
No GUI or plotting code lives here.
"""

import math
import numpy as np

# ── Physical constants ────────────────────────────────────────────────────────
G       = 9.81    # gravitational acceleration  (m/s²)
RHO_AIR = 1.225   # sea-level air density        (kg/m³)


# ─────────────────────────────────────────────────────────────────────────────
#  STATE VECTOR LAYOUT
#  index:  0   1   2   3    4    5    6
#  value:  x   y   z   vx   vy   vz   m
# ─────────────────────────────────────────────────────────────────────────────

def derivatives(t, state, params, phase):
    """
    Compute d/dt [x, y, z, vx, vy, vz, m] at the given state.

    Parameters
    ----------
    t      : float        – current time (s)
    state  : ndarray[7]   – current state vector
    params : dict         – rocket parameters
    phase  : 'thrust' | 'coast'

    Returns
    -------
    ndarray[7]  – time derivatives of the state
    """
    x, y, z, vx, vy, vz, m = state

    thrust    = params["thrust"]
    burn_time = params["burn_time"]
    Cd        = params["Cd"]
    A         = params["A"]
    m_fuel    = params["m_fuel"]

    el = math.radians(params["angle_el"])
    az = math.radians(params["angle_az"])

    # Mass flow rate (linear depletion during thrust, zero during coast)
    mdot = -m_fuel / burn_time if phase == "thrust" else 0.0

    # ── Drag force ────────────────────────────────────────────────────────────
    v_mag = math.sqrt(vx**2 + vy**2 + vz**2)
    if v_mag > 0 and params.get("drag", True):
        F_drag = 0.5 * RHO_AIR * Cd * A * v_mag**2
        drag_x = -F_drag * vx / v_mag
        drag_y = -F_drag * vy / v_mag
        drag_z = -F_drag * vz / v_mag
    else:
        drag_x = drag_y = drag_z = 0.0

    # ── Thrust direction unit vector ──────────────────────────────────────────
    # elevation from horizontal; azimuth in the XZ plane
    thrust_x = math.cos(el) * math.cos(az)
    thrust_y = math.sin(el)
    thrust_z = math.cos(el) * math.sin(az)

    # ── Net forces → accelerations ────────────────────────────────────────────
    if phase == "thrust":
        ax_ = (thrust * thrust_x + drag_x) / m
        ay_ = (thrust * thrust_y + drag_y - m * G) / m
        az_ = (thrust * thrust_z + drag_z) / m
    else:
        ax_ = drag_x / m
        ay_ = (drag_y - m * G) / m
        az_ = drag_z / m

    return np.array([vx, vy, vz, ax_, ay_, az_, mdot])


# ─────────────────────────────────────────────────────────────────────────────
#  INTEGRATORS
# ─────────────────────────────────────────────────────────────────────────────

def euler_step(t, state, h, params, phase):
    """Forward-Euler step. First-order accurate — O(h) global error."""
    new_state = state + h * derivatives(t, state, params, phase)
    new_state[6] = max(new_state[6], params["m_dry"])   # clamp mass
    return new_state


def rk4_step(t, state, h, params, phase):
    """
    Classic fourth-order Runge-Kutta step.
    Samples the slope at 4 points within the interval and takes a
    weighted average, giving O(h⁴) global accuracy.
    """
    k1 = derivatives(t,       state,             params, phase)
    k2 = derivatives(t + h/2, state + h/2 * k1, params, phase)
    k3 = derivatives(t + h/2, state + h/2 * k2, params, phase)
    k4 = derivatives(t + h,   state + h   * k3,  params, phase)

    new_state = state + (h / 6) * (k1 + 2*k2 + 2*k3 + k4)
    new_state[6] = max(new_state[6], params["m_dry"])
    return new_state


# ─────────────────────────────────────────────────────────────────────────────
#  FULL SIMULATION
# ─────────────────────────────────────────────────────────────────────────────

def simulate(params, h, method="rk4"):
    """
    Run a complete two-phase rocket simulation.

    Phase 1 – Thrust:  engine on, mass decreasing linearly until burn_time.
    Phase 2 – Coast:   engine off, constant mass, drag + gravity only.
    Landing is pinned with a 50-iteration bisection root-find.

    Parameters
    ----------
    params : dict   – rocket parameters (see DEFAULTS in config.py)
    h      : float  – time step (s)
    method : str    – 'rk4' or 'euler'

    Returns
    -------
    dict with keys:
        times, states, burnout_idx, burnout_t,
        max_alt, total_range, flight_time, burnout_speed, impact_speed,
        method, h
    """
    step_fn = rk4_step if method == "rk4" else euler_step

    el = math.radians(params["angle_el"])
    az = math.radians(params["angle_az"])
    v0 = params["v0"]

    # Initial state: [x, y, z, vx, vy, vz, m]
    state = np.array([
        0.0,
        0.0,
        0.0,
        v0 * math.cos(el) * math.cos(az),
        v0 * math.sin(el),
        v0 * math.cos(el) * math.sin(az),
        params["m_total"],
    ])

    times  = [0.0]
    states = [state.copy()]
    t      = 0.0
    burn   = params["burn_time"]

    # ── Phase 1: powered thrust ───────────────────────────────────────────────
    while t < burn:
        dt    = min(h, burn - t)
        state = step_fn(t, state, dt, params, "thrust")
        t    += dt
        times.append(t)
        states.append(state.copy())

    burnout_t = t
    burnout_s = state.copy()

    # ── Phase 2: coast until rocket hits the ground ───────────────────────────
    for _ in range(500_000):
        if state[1] < 0:
            break
        state = step_fn(t, state, h, params, "coast")
        t    += h
        times.append(t)
        states.append(state.copy())

    # ── Bisection root-find: exact y=0 crossing ───────────────────────────────
    if len(states) >= 2 and states[-2][1] >= 0 and states[-1][1] < 0:
        t_lo, t_hi = times[-2], times[-1]
        s_lo = states[-2].copy()
        for _ in range(50):
            t_mid = (t_lo + t_hi) / 2
            s_mid = step_fn(t_lo, s_lo, t_mid - t_lo, params, "coast")
            if s_mid[1] >= 0:
                t_lo, s_lo = t_mid, s_mid
            else:
                t_hi = t_mid
        times[-1]  = t_mid
        states[-1] = s_mid

    times  = np.array(times)
    states = np.array(states)   # shape: (N, 7)
    bi     = np.searchsorted(times, burnout_t)

    return {
        "times":         times,
        "states":        states,
        "burnout_idx":   bi,
        "burnout_t":     burnout_t,
        "max_alt":       states[:, 1].max(),
        "total_range":   math.sqrt(states[-1, 0]**2 + states[-1, 2]**2),
        "flight_time":   times[-1],
        "burnout_speed": float(np.linalg.norm(burnout_s[3:6])),
        "impact_speed":  float(np.linalg.norm(states[-1, 3:6])),
        "method":        method,
        "h":             h,
    }
