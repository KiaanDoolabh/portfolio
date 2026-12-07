# Single-Cycle RISC-V Processor (RV32I) in SystemVerilog

A single-cycle RV32I processor completed for **ECEN 4243 – Computer Architecture** at Oklahoma State University (Lab 2, Spring 2026), with lab partner Landon Schultz. We started from a partial datapath and extended the datapath, controller and memory interface until the core ran the RV32I user-level instruction set, then verified it in ModelSim and synthesized it with Synopsys Design Compiler.

## What we added

- **Instruction support** across every RV32I group:
  - arithmetic and logic: `add sub and or xor` and the immediate forms `addi andi ori xori`
  - shifts: `sll srl sra slli srli srai`
  - compares: `slt sltu slti sltiu`
  - upper immediates: `lui auipc`
  - branches: `beq bne blt bge bltu bgeu`
  - jumps: `jal jalr`
  - loads and stores: `lb lbu lh lhu lw sb sh sw`
- **Datapath changes**:
  - an immediate-extension unit for I/S/B/U/J formats
  - PC-relative paths for `auipc` and `jal`
  - a branch comparator
  - load extension for byte and halfword loads
  - store merging for `sb` and `sh`
- **Controller**: main decoder and ALU decoder rewritten for the full opcode/funct3/funct7 space.

## Verification

- `riscvtest/` holds assembly test programs, from small checks up to a mixed test that exercises every instruction type in one run, plus a Fibonacci program. `make` builds them into `.memfile` images for the testbench.
- `testing/` has one test program for each instruction.
- After each run the register file was dumped with `examine -hex` in ModelSim and compared with hand-computed values:

<p align="center"><img src="Submission Files/register_verification.png" width="480" alt="Register verification table"></p>

## Synthesis (Synopsys Design Compiler, Sky90 standard cells)

| Metric | Result |
|---|---|
| Total cell area | 33,965 µm² (register file ≈ 78%) |
| Highest clock met | 200 MHz (5.0 ns, +0.10 ns slack) |

The pipelined version of this core, built in Lab 3, is in [RISC-V-Pipelined-CPU](../RISC-V-Pipelined-CPU).

## Repository layout

| Path | Contents |
|---|---|
| `hdl/riscv_single.sv` | Processor, memories and testbench |
| `hdl/riscv_single.do`, `wave.do` | ModelSim compile/run script and waveform setup |
| `riscv_singleviv.sv`, `lab2/`, `scripts/setup.tcl` | Vivado (FPGA) version of the design and project sources |
| `riscvtest/`, `testing/` | Assembly test programs, Makefile and generated memory images |
| `bne/`, `xor/`, `regression/` | Snapshots used while debugging individual instructions |
| `CompArch_Lab2_Report (1).pdf` | Full lab report |

## Running the simulation

```bash
cd riscvtest && make          # needs the riscv64-unknown-elf toolchain
cd ../hdl && vsim -do riscv_single.do
```

A successful run writes 25 to address 100 and prints `Simulation Succeeded`.

Reference: Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition*.
