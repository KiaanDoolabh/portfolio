# Transistor-Level 4-Bit ALU (TSMC 16 nm FinFET)

Final project for **ECEN 4303 – Digital Integrated Circuit Design** at Oklahoma State University (Fall 2026). It's a clocked 4-bit unsigned ALU built entirely from transistor-level cells I designed earlier in the course: inverters and logic gates, a D flip-flop (Lab 5) and a 4-bit adder/subtractor (Lab 6). It was designed in **Cadence Virtuoso** and simulated with **Spectre** on the TSMC 16 nm FinFET process.

![Top-level ALU schematic](sch_ALU4.png)

## Design

| Block | Contents |
|---|---|
| Registers | 15 D flip-flops on one clock: A (4), B (4), opcode (2), result R (4), overflow (1) |
| `ADDSUB4_X1` | 4-bit adder/subtractor. B is inverted by XOR gates, carry-in = op0, overflow = carry-out XOR op0. **160 transistors.** |
| `MULT4` | 4×4 array multiplier: 16 AND gates and 3 rows of full adders, with an OR4 on the upper product bits for overflow. **444 transistors.** |
| `ALUMUX` | Selects the result: sum/difference or product, forced to 0 for the invalid opcode 11 |

Opcodes: `00` add · `01` subtract · `10` multiply · `11` invalid (outputs 0).

Inputs and the opcode are captured on one rising edge. The arithmetic blocks then settle, and the result and overflow are captured on the next edge.

## Results (VDD = 0.8 V, T = 1000 ps, 20 ps input edges)

| Operation | Worst-case delay | Average power |
|---|---|---|
| Addition | 105.6 ps | 43.1 µW |
| Subtraction | 104.4 ps | 66.6 µW |
| Multiplication | 94.0 ps | 53.3 µW |

- **Timing:** the slowest path (addition) takes 105.6 ps, including the input registers' clock-to-Q time. That leaves 894 ps (89% of the 1 GHz clock period) for result-register setup.
- **Correctness:** 13 of 13 vectors for parts 1–3 and 8 of 8 opcode-switching vectors for part 4 match the expected R and OVF. Overflow handling is checked for every operation, including the edge cases (1111 + 0001, 0000 − 0001, 1111 × 1111).

| | |
|---|---|
| ![Adder/subtractor](sch_ADDSUB4_X1.png) | ![Multiplier](sch_MULT4.png) |
| ![Addition waveforms](wave_part1.png) | ![Power](power.png) |

The full write-up, with every waveform and per-vector delay, is in [`ECEN4303_ALU_Final_Project.pdf`](ECEN4303_ALU_Final_Project.pdf).

*The TSMC PDK and the Cadence library are not included. They're licensed to the university.*
