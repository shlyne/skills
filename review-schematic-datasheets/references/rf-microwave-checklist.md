# RF, microwave, pulse, and high-speed checklist

Use this checklist only when the design includes RF/microwave paths, high-power injection, monitored transients, nanosecond envelopes/pulses, or high-speed differential links.

## Define the stimulus and acceptance criteria

- Distinguish a GHz carrier gated by a nanosecond envelope from a unipolar nanosecond voltage/current pulse.
- Record carrier band, modulation/envelope, source impedance, forward/reflected power, duty cycle, repetition rate, pulse width/rise time, and reference plane.
- Record the protected port's allowed voltage/current/energy and functional pass criteria.
- Identify calibration, fixture, cable, probe, de-embedding, and uncertainty assumptions.

## Isolation and injection paths

- Trace injection, monitor, supply, remote-sense, shield, ground, and companion-board paths separately in the netlist.
- Check whether remote sensing, control, chassis, or instrumentation unintentionally bypasses the intended isolation network.
- For inductors, ferrites, chokes, and filters, require exact MPN impedance curves, self-resonant behavior, bias dependence, voltage/current/pulse ratings, and preferably S-parameters.
- Treat `|X_L| = 2πfL`, ideal capacitance, and lumped divider equations as preliminary screening only outside the component's validated lumped region.
- Do not infer GHz isolation from a generic inductance/value and package alone.

## Differential and high-speed interfaces

- Verify symmetry, common-mode range, differential impedance, termination, return path, stubs, connector transitions, and ESD/protection capacitance.
- A common-mode choke is not automatically differential-mode protection or DC isolation.
- Require the exact protection/choke S-parameters or insertion-loss data over the used spectrum.
- Use layout evidence and, where relevant, channel simulation plus eye/BER measurement.

## Ratings and geometry

- Power rating does not replace working-voltage, single-pulse, peak-current, saturation, DCR, temperature-rise, creepage, clearance, and parasitic checks.
- Correct symbol pin numbers do not prove footprint land pattern or pin-1 orientation; inspect library/PCB evidence.
- Check stackup, material, controlled impedance, reference planes, launch geometry, via transitions, ground stitching, and test-fixture boundaries.

## Measurement bandwidth and time scale

- Compare sensor conversion time, analog bandwidth, sampling rate, probe bandwidth, record length, and trigger method with the event being claimed.
- A slow current/power monitor can characterize average or envelope energy but cannot establish a nanosecond peak.
- Use calibrated RF monitor ports, couplers, detectors, high-bandwidth oscilloscopes/probes, or other instruments appropriate to the stated reference plane.

## Minimum verification plan

- VNA: calibrated/de-embedded S11/S21 across the complete band and relevant bias/build variants.
- Digital link: impedance evidence plus eye/BER under worst credible conditions.
- DC/startup: rail drop, ripple, sequencing, inrush, reset, and recovery.
- High power: staged testing with defined source, monitoring, interlocks, and stop conditions.
- Preserve test configuration, serial/build variant, calibration date, raw data, uncertainty, and acceptance threshold.
