# Rocket Flight Simulator

A desktop app that simulates a rocket's powered ascent and ballistic coast in 2D or 3D, compares **Euler** and **4th-order Runge–Kutta (RK4)** integration side by side, and animates the flight. Built in Python with PyQt5 and Matplotlib as the final project for **ECEN 4293 – Python with Numerical Methods** at Oklahoma State University.

![Trajectory view](docs/trajectory.png)

## Features

- **Physics model** – a 7-element state vector (x, y, z, vₓ, v_y, v_z, m) with thrust along the launch heading, quadratic air drag, gravity and linear fuel burn. The flight is split into a thrust phase and a coast phase.
- **Two integrators** – Euler and RK4 run on the same inputs so their trajectories can be compared directly.
- **Accurate landing point** – the ground crossing is pinned down with a 50-step bisection search instead of stopping at the last time step.
- **Step-size study** – reruns both methods at h = 0.1, 0.05 and 0.01 s to show how each converges.
- **2D and 3D modes** – launch elevation and azimuth control the 3D heading.
- **Animated scene** – procedural sky gradient, fractal-noise clouds, layered mountains and a textured ground, with a live readout of time, altitude, speed and flight phase. Animations export to GIF or MP4.
- **Responsive UI** – simulations run on a background `QThread`, so the window never freezes.

| Animation | Step-size study |
|---|---|
| ![Animation](docs/animation.png) | ![Step-size study](docs/step_size_study.png) |

## Default run

With the default rocket (20 kg total, 8 kg fuel, 2,500 N thrust for 5 s, 80° launch, drag on, h = 0.01 s):

| Result | RK4 | Euler |
|---|---|---|
| Max altitude | 6,019 m | 6,016 m |
| Range | 2,423 m | 2,422 m |
| Flight time | 74.2 s | 74.2 s |
| Burnout speed | 609 m/s | |
| Impact speed | 191 m/s | |

## Project layout

| File | Purpose |
|---|---|
| `main.py` | Entry point; applies the dark theme and opens the window |
| `physics.py` | ODE right-hand side, Euler/RK4 steps, two-phase simulation and landing search (no GUI code) |
| `gui.py` | PyQt5 window: parameter inputs, plots, step-size study, animation and export |
| `rocket_drawing.py` | Procedural scenery and the rocket/flame drawings for the 2D and 3D animations |
| `config.py` | Default parameters and the colour palette |

## Running

```bash
pip install -r requirements.txt
python main.py
```

MP4 export also needs [ffmpeg](https://ffmpeg.org/download.html) on your PATH. GIF export works without it.

---
Kiaan Doolabh · Computer Engineering, Oklahoma State University
