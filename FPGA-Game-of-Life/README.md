# Game of Life on FPGA – Digital Logic Design Final Project (Spring 2024)

Final project for Digital Logic Design at Oklahoma State University. The goal is to run Conway's Game of Life on an 8×8 grid in SystemVerilog, show it over HDMI on a Zynq-7000 FPGA board, and seed the starting grid from a linear-feedback shift register (LFSR).

> **Status:** unfinished coursework. The instructor provided the grid datapath (`SV/datapath.sv`), the register and mux library and the HDMI output. My part was the LFSR seed generator and its testbench.

## My work

- `SV/lfsr.sv` – Fibonacci LFSRs in two widths: 8-bit for testing and 64-bit for seeding the full 8×8 grid. Each shifts one pseudo-random bit per clock.
- `SV/lfsr_tb.sv`, `SV/run.do` – a testbench that runs the LFSR from a fixed seed, measures how long it takes to repeat, and writes the outputs to a file.

## Layout

| Path | Contents |
|---|---|
| `SV/` | Datapath, register and mux library, LFSR and testbench |
| `datapath_control/` | Early datapath and control experiments |
| `code/` | Course-provided Java/C reference model of the Game of Life, used to generate golden test vectors |
| `Vivado/Project/Project.srcs/` | Top-level design, HDMI output and pin constraints |
