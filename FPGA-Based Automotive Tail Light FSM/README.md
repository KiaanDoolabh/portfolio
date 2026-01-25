Automotive Tail Light Controller (FSM)
Overview

This project implements an automotive tail light controller using a Moore-style Finite State Machine (FSM) written in SystemVerilog. The design models realistic left turn, right turn, and hazard light behavior similar to classic automotive signaling systems and is deployed on FPGA hardware.

The project emphasizes sequential logic design, HDL best practices, and hardware verification through simulation and on-board testing.

Features

Moore-style FSM implementation

Left turn, right turn, and hazard light modes

Sequential light activation pattern (LA → LB → LC / RA → RB → RC)

Clock divider to scale a 125 MHz FPGA clock to human-visible timing

Reset functionality to return the system to a known safe state

Fully simulated and validated before hardware deployment

Technical Details

HDL: SystemVerilog

FSM Type: Moore finite state machine

Clocking: External 125 MHz FPGA clock with internal clock divider

Verification: ModelSim testbench and waveform analysis

Implementation: FPGA board using switches for inputs and LEDs for outputs

Key FSM components include:

State register

Next-state logic

Output logic

Clock divider module

Inputs

left — Initiates left turn signal sequence

right — Initiates right turn signal sequence

reset — Returns FSM to idle state (all lights off)

Outputs

LA, LB, LC — Left-side tail lights

RA, RB, RC — Right-side tail lights

Verification & Debugging

Simulated FSM behavior using ModelSim prior to hardware implementation

Displayed CURRENT_STATE and NEXT_STATE signals in waveforms for debugging

Validated correct sequencing, timing, and reset behavior

Deployed and tested on FPGA hardware using onboard switches and LEDs

Tools & Technologies

SystemVerilog

ModelSim

Vivado

FPGA development board

Linux-based development environment

Learning Outcomes

Practical experience designing and debugging FSMs

Understanding of clocking, timing, and synchronization in digital systems

HDL-based hardware verification workflows

FPGA implementation and real-world I/O integration

Future Improvements

Parameterized timing control

Support for additional automotive lighting patterns

Seven-segment or HDMI output for enhanced debugging

Power and performance optimizations

Author

Kiaan Doolabh
Computer Engineering | Oklahoma State University
