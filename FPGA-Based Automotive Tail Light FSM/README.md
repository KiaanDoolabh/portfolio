# Automotive Tail Light Controller (Moore FSM on FPGA)

A SystemVerilog Moore finite state machine that drives the sequential tail lights of a classic Ford Thunderbird: left turn, right turn and hazard modes. It was simulated in ModelSim and deployed on a Zynq-7000 FPGA board with Vivado. Digital Logic Design lab, Oklahoma State University.

<p align="center"><img src="Lab3/graphviz/fsm.dot.png" width="520" alt="State diagram"></p>

## Behaviour

| Input | Sequence (LC LB LA \| RA RB RC) |
|---|---|
| `L` | `001` → `011` → `111` → off (left lights sweep outward) |
| `R` | `100` → `110` → `111` → off |
| `L` and `R` together (hazard) | both sides sweep together → all six on → off |
| `reset` | returns to the idle state `S0` with every light off |

- **10 states** (`S0`–`S9`): an idle state plus three states each for left, right and hazard. The design keeps the state register, next-state logic and outputs separate.
- **Clock divider**: a 27-bit counter turns the board's 125 MHz clock into a step of about 1 Hz, slow enough to see the sweep.
- **I/O**: switches for `L`, `R` and `reset`; six on-board LEDs for the lights.

## Files

| Path | Contents |
|---|---|
| `Lab3/SV/fsm.sv` | The FSM |
| `Lab3/SV/clk_div.sv` | Clock divider |
| `Lab3/SV/fsm_tb.sv`, `tb.sv`, `fsm.do`, `run.do` | Testbenches and ModelSim scripts |
| `Lab3/Vivado/Lab1/Lab1.srcs/` | Top-level wrapper and pin constraints (`constr.xdc`) for the FPGA |
| `Lab3/*_Report.txt`, `Lab3/*_Schematic.png` | Vivado timing, utilization and power reports, and synthesized schematics |
| `Lab3/lab3/lab3.pdf` | Lab report (LaTeX source alongside) |
| `Lab3/graphviz/` | State-diagram source |

## Running the simulation

```bash
cd Lab3/SV
vsim -do fsm.do
```
