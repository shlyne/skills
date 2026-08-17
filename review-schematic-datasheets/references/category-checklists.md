# Circuit review checklists

Apply only relevant rows after the artifact, exact-part, assembly-variant, and cross-board gates pass. Trace every check through the netlist and cite applicable official evidence. A schematic check cannot prove a layout-, simulation-, or measurement-dependent property.

## Assembly variants and cross-board interfaces

- Identify fitted, DNP/DNI, option-resistor, and mutually exclusive populations for the reviewed build.
- Check that option networks cannot create illegal simultaneous states under another documented variant.
- Verify connector pin maps, cable orientation, shields, grounds, and hot-plug order against the exact mating board.
- For FPGA links, confirm exact device/package, bank assignment, bank voltages, configuration mode, and matching XDC/constraints before recommending pin or bank changes.
- Keep board-local facts separate from assumptions about companion boards, instruments, fixtures, or firmware.

## Power and protection

- Confirm every power/ground pin, exposed pad, analog rail, reference rail, and backup rail is connected as required.
- Check input range, nominal tolerance, ripple, transient response, current, dropout/headroom, inrush, current limit, thermal path, and efficiency.
- Check capacitor value at bias and temperature, ESR/ESL, dielectric, voltage rating, placement requirement, and quantity.
- Check local high-frequency decoupling per supply pin/group plus bulk capacitance and return path.
- Check regulator compensation, feedback values, enable thresholds, soft start, power-good, discharge, and reverse-current paths.
- Check absolute maximum, recommended operating conditions, junction temperature, resistor/capacitor/inductor/diode/MOSFET derating, surge energy, and fuse coordination.
- Check TVS working/standoff/clamp voltage, leakage, capacitance, surge rating, placement, and return path.
- Check reverse polarity, hot plug, back-power, phantom-power, latch-up, and unpowered-I/O injection.

## FPGA, MCU, SoC, and memory

- Check all rail voltages, bank assignments, reference voltages, analog supplies, and sequencing.
- Check boot straps, mode pins, pulls, sampling time, default state, and conflicts with attached devices.
- Check reset source, threshold, pulse width, rise/fall constraints, watchdog, debug, and programming access.
- Check configuration memory size/mode, address straps, write protect, hold/reset, and required pulls.
- Check unused, reserved, DNU, and NC pins exactly as documented; never equate NC with ground.
- Check DDR/SDRAM topology, termination, VREF/VTT, byte lanes, clocks/strobes, and length/skew constraints.
- Check flash/EEPROM voltage, timing, endurance, decoupling, and level compatibility.

## Clocks

- Check source type, frequency, tolerance, jitter/phase noise, duty cycle, amplitude, common mode, load capacitance, ESR, drive level, startup margin, and temperature range.
- Verify crystal capacitors include pin/PCB parasitics; cite the manufacturer formula.
- Check oscillator enable/default state, supply filtering, termination, differential standard, and unused clock inputs.
- Check PLL reference limits and clock-domain requirements.

## Digital interfaces and transceivers

- Check logic standards, VIH/VIL/VOH/VOL, absolute maximums, fail-safe behavior, unpowered states, and direction control.
- Check differential polarity, pair membership, common mode, impedance, termination location/value, biasing, and AC-coupling orientation.
- For USB, Ethernet, PCIe, CAN, RS-485, LVDS, HDMI, and similar links, check mandated magnetics/chokes, ESD capacitance, termination, shield/chassis strategy, and connector pinout.
- Check I2C/SMBus pull-up voltage/value, bus capacitance, rise time, address conflicts, and level shifting.
- Check SPI/UART contention, idle levels, series damping, and external connector exposure.

## ADC, DAC, and analog

- Check analog/digital rails and grounds, reference source range/noise/current/stability/decoupling, and reference startup.
- Check input common-mode and differential range, source impedance, acquisition settling, anti-alias/reconstruction filtering, and input protection.
- Check op-amp input/output range, rail headroom, GBW, slew rate, noise, bias/current errors, capacitive-load stability, feedback stability, and shutdown state.
- Check ADC driver settling and kickback; check DAC output compliance, load, glitch, and power-on value.
- Recalculate gain, offset, cutoff, bias, and tolerance using cited formulas.

## Final global pass

- Check connector pin numbering and mating-side orientation.
- Check hidden power pins, hierarchical labels, net ties, duplicated labels, isolated nets, single-pin nets, and unexpected multi-driver nets.
- Check test points and production programming access.
- Check power-up/down sequence, brownout, reset release, and partial-power behavior.
- Check every no-connect marker against the exact package pin table.
