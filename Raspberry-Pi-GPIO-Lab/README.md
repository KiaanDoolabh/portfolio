# Raspberry Pi GPIO Lab

Basic I/O operations using C/C++ and the WiringPi library on a Raspberry Pi.

## Authors
- Kiaan Doolabh
- Hayden Taylor

## Overview

This lab explores GPIO (General Purpose Input/Output) programming on a Raspberry Pi, focusing on controlling LEDs and reading button inputs using the WiringPi library.

## Exercises

### Exercise 1: LED Control & Circuit Analysis
- Built a circuit with two LEDs connected to GPIO pins
- Wrote C code to turn on LEDs using WiringPi
- Measured voltage and current with different resistor values (220Ω and 110Ω)
- Analyzed how resistor values affect LED brightness and current flow

### Exercise 2: Binary Counter
- Built a 4-LED circuit that counts in binary (0000 → 1111)
- Implemented sequential LED control to display binary numbers

### Exercise 3: Button Input
- Added a switch/button to the circuit
- Programmed GPIO pin 23 to read button state
- Toggles LED on pin 18 when button is pressed

## Technologies Used
- Raspberry Pi
- WiringPi Library
- C/C++

## Key Concepts
- GPIO pin configuration
- Digital output (LED control)
- Digital input (button reading)
- Circuit analysis (voltage, current, resistance)
- Using transistors to drive LEDs
