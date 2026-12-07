# 5-Stage Pipelined RISC-V Processor (RV32I) in SystemVerilog

A five-stage pipelined RV32I processor (Fetch → Decode → Execute → Memory → Writeback) with a hazard unit. Built for **ECEN 4243 – Computer Architecture** at Oklahoma State University (Lab 3, Spring 2026) with lab partner Landon Schultz. It extends our [single-cycle core from Lab 2](../RISC-V-Single-Cycle-CPU). We verified it in ModelSim and compared it with the single-cycle design after ASIC synthesis in Synopsys Design Compiler.

## Design

- **Pipeline registers** (`regD`, `regE`, `regM`, `regW`) carry the operands, control signals and destination register between stages. Enable and clear inputs let the pipeline stall and flush.
- **Hazard unit** (`hazard` module in `lab3/hdl/riscv_pipelined.sv`):
  - **Forwarding** – routes ALU results from the Memory or Writeback stage straight into Execute. When both stages match, the newer Memory value wins, and x0 is never forwarded.
  - **Load-use stall** – holds Fetch and Decode for one cycle and inserts a bubble in Execute when an instruction needs a value that is still being loaded.
  - **Control hazards** – a taken branch or jump flushes the two younger instructions on the wrong path.
- **Full RV32I support** carried over from Lab 2, including byte and halfword loads and stores (`loadext`, `storemerge`).

## Verification

Test programs in `lab3/riscvtest/` were assembled into memory images and run in ModelSim:

- `riscvtest` – the course reference test. It must write 25 to address 100.
- `pipe-test` – chains of instructions where each one depends on the result before it, so it only passes if forwarding works.
- `test_hw2` – uses every RV32I instruction, from arithmetic to branches, jumps, loads and stores.
- `fib` and `gfinv` – larger programs (Fibonacci and a GF(2⁸) multiplicative inverse).

![pipe-test waveform](lab3/report_material/pipe-test_simWave.png)

## Synthesis: pipelined vs. single-cycle

Synopsys Design Compiler W-2024.09, Sky90 standard-cell library (typical corner, 1.2 V, 25 °C).

| | Single-cycle (Lab 2) | Pipelined (Lab 3) |
|---|---|---|
| Total cell area | 33,965 µm² | 56,051 µm² |
| Sequential area | 13,108 µm² | 33,141 µm² |
| Highest clock met | 200 MHz | **300 MHz** |
| Hazard-unit area | – | 236 µm² (0.4%) |

Pipelining raised the clock frequency by 1.5× and cost about 65% more area, mostly in pipeline registers. At 300 MHz the critical path is the half-cycle register-file write from the Writeback register. Full reports are in `lab3/CompArch_Lab3_SubFile/` and `lab3/report_material/`.

## Repository layout

| Path | Contents |
|---|---|
| `lab3/hdl/riscv_pipelined.sv` | Processor, hazard unit, memories and testbench |
| `lab3/hdl/riscv_pipelined.do`, `wave.do` | ModelSim scripts |
| `lab3/riscvtest/`, `lab3/testing/` | Assembly test programs, Makefile and memory images |
| `lab3/report_material/` | Waveforms and Design Compiler reports for both cores |
| `lab3/CompArch_Lab3_SubFile/` | Submitted report, final RTL and synthesis results |

## Running

```bash
cd lab3/riscvtest && make      # needs the riscv64-unknown-elf toolchain
cd ../hdl && vsim -do riscv_pipelined.do
```

Reference: Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition*, Ch. 7.
