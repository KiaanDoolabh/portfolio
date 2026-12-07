# Kiaan Doolabh: Engineering Portfolio

All of my coursework from the B.S. in Computer Engineering at **Oklahoma State University** (2023–2027), plus my personal projects, is in this repository, one folder per project. Several of the larger projects also have a standalone repository; those are linked in the last column.

Kiaan Doolabh · kiaandoolabh@gmail.com · [github.com/KiaanDoolabh](https://github.com/KiaanDoolabh)

## Computer architecture and digital design

| Project | Course | Tools | Summary | Repo |
|---|---|---|---|---|
| [5-Stage Pipelined RISC-V CPU](RISC-V-Pipelined-CPU) | ECEN 4243 | SystemVerilog, ModelSim, Design Compiler | RV32I pipeline with forwarding, load-use stalls and branch flushing. Reaches 300 MHz in Sky90 synthesis, 1.5× the single-cycle core. | [↗](https://github.com/KiaanDoolabh/riscv-pipelined-cpu) |
| [Single-Cycle RISC-V CPU](RISC-V-Single-Cycle-CPU) | ECEN 4243 | SystemVerilog, RISC-V GCC, Vivado | Runs every RV32I instruction; checked register by register against hand-computed values | [↗](https://github.com/KiaanDoolabh/riscv-single-cycle-cpu) |
| [Transistor-Level 4-Bit ALU](Transistor-Level-ALU) | ECEN 4303 | Cadence Virtuoso, Spectre, TSMC 16 nm | Clocked add/subtract/multiply ALU built from my own transistor-level cells. Meets a 1 GHz clock at 0.8 V; all 21 test vectors pass | — |
| [FPGA Automotive Tail Light FSM](FPGA-Based%20Automotive%20Tail%20Light%20FSM) | Digital Logic Design | SystemVerilog, Vivado | 10-state Moore FSM with a clock divider, running on a Zynq-7000 board | — |
| [FPGA Game of Life](FPGA-Game-of-Life) | Digital Logic Design | SystemVerilog | Final project (unfinished). My part: LFSR seed generator and testbench | [↗](https://github.com/KiaanDoolabh/fpga-game-of-life) |

## Hardware and embedded

| Project | Course | Tools | Summary | Repo |
|---|---|---|---|---|
| [PCB Designs](PCB-Designs) | ECEN 4013 + earlier coursework | KiCad | Dual-rail LM317/LM337 power supply with Gerbers, and a GPS/IMU logger carrier board | [↗](https://github.com/KiaanDoolabh/pcb-designs) |
| [GPS/IMU Data Logger](GPS-IMU-Data-Logger) | ECEN 4013 (team) | C++ / Pico SDK, PyQt | Pico 2 firmware and desktop GUI. My part: the PCB layout | [↗](https://github.com/KiaanDoolabh/gps-imu-data-logger) |
| [Raspberry Pi GPIO Lab](Raspberry-Pi-GPIO-Lab) | ECEN 3213 | C/C++, WiringPi | LED control, a 4-bit binary counter and button input | — |

## Software engineering and machine learning

| Project | Course | Tools | Summary | Repo |
|---|---|---|---|---|
| [Custom Object Detection](Custom-Object-Detection) | ECEN 4273 (team) | Python, YOLO, Jenkins, pytest | Detects Daleks and lightsabers with a CI/CD pipeline. My part: the lightsaber dataset pipeline and label-review tool | [↗](https://github.com/KiaanDoolabh/custom-object-detection) |
| [Godot Maze Game](Godot-Maze-Game) | ECEN 4273 (team) | Godot 4, GDScript | Random mazes, patrolling enemies, an exit and sound effects. My part: the collectibles system | [↗](https://github.com/KiaanDoolabh/godot-maze-game) |
| [Kubernetes Deployment](ECEN4273_HW5) | ECEN 4273 | Kubernetes, Docker, PowerShell | nginx Deployment and Service on Minikube, with scaling and self-healing | — |

## Numerical methods and scientific computing

| Project | Course | Tools | Summary | Repo |
|---|---|---|---|---|
| [Rocket Flight Simulator](Rocket-Flight-Simulator) | ECEN 4293 | Python, PyQt5, NumPy, Matplotlib | Compares Euler and RK4 trajectories in 2D and 3D, with a step-size study and animated flights | [↗](https://github.com/KiaanDoolabh/rocket-flight-simulator) |
| [Numerical Methods Labs](Numerical-Methods-Python) | ECEN 4293 | Python, NumPy | From-scratch FFT, cubic splines, root-finding convergence analysis, Sobel edge detection, maze solving | [↗](https://github.com/KiaanDoolabh/numerical-methods-python) |
| [Cellular Automaton](Cellular-Automaton) | ECEN 4293 (team) | Python, NumPy, Matplotlib | Rule sets defined in JSON: Conway, HighLife, Seeds, Day & Night | [↗](https://github.com/KiaanDoolabh/cellular-automaton) |

## Computer science

| Project | Course | Tools | Summary |
|---|---|---|---|
| [Data Structures & Algorithms](CS3353-Data-Structures) | CS 3353 | C++ | Hand-written linked lists, stack, BST, recursive backtracking and sorting algorithms |
| [Programming Languages](Programming-Languages) | CS 3363 | Haskell, Erlang, Prolog, Ruby, Scheme, SML, MATLAB | Quicksort, an Erlang gen_server chat system, Prolog map four-coloring, a BST, tail recursion |
| [Unix Text Processing Tool](Unix%20Text%20Processing%20Tool) | Unix programming | Bash | One CLI that wraps `grep`, `awk`, `sed` and `wc` |
| [Unix Shell Scripts](Unix-Shell-Scripts) | Unix programming | Bash | Control flow, arrays, redirection, file cleanup |
| [Connect Four](Python-Labs/Lab2) | Intro Python | Python | Object-oriented console game with a CPU opponent |
| [C/C++ Labs](C-Cpp-Labs) · [Java Labs](Java-Labs) · [Python Lab 1](Python-Labs/Lab1) | Intro programming | C, C++, Java, Python | Introductory programming labs |

## Personal projects

| Project | Tools | Summary | Repo |
|---|---|---|---|
| [Horae: Prayer Companion PWA](Horae-Prayer-App) | JavaScript, Supabase, Deno, Web Push | Installable app that works offline, syncs across devices through Supabase, and sends scheduled push notifications from a server function. [Live demo](https://kiaandoolabh.github.io/horae-prayer-app/) | [↗](https://github.com/KiaanDoolabh/horae-prayer-app) |

---
Team projects credit every teammate in their own README. See [AI-DISCLAIMER.md](AI-DISCLAIMER.md) for how AI tools were used.
