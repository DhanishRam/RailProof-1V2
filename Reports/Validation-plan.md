# What would disprove the R5 model?

The board is unbuilt. These are predictions and a plan for future validation. No bench result is implied. Keep the direct simulation records in the release as the comparison data.

| Question | Controlled comparison | Prediction and rejection condition |
|---|---|---|
| Does the repeated step matter? | Use the same A waveform and B preload. Compare a 10 µs high plateau with a 5.2 µs period. Reference each port to its own pre-event mean. | The R3 model goes from 19.24 to 31.80 mV at B. If repetition does not worsen B under the same conditions, check resonance, source impedance and actual current waveform. |
| Does location matter at equal capacitance? | Compare one 100 µF part at the bank and the same part at B in the controls. Compare single pulses on R1 and E. | B favors its own site by about 3.05 mV in the burst. The equal-area virtual split predicts 19.40 mV compared with about 29.91 mV shared. Distinguish physical E from the virtual control. |
| How much does C15 help? | Use the R5 layout with C14 fitted. Compare C15 installed and removed, recording the local bias and edge current. Recheck regulator stability after any population change. | Expect a smaller B burst with C15. An R4-to-R5 physical comparison alone also changes input bypass and bank access. The strip-only comparison isolates the output storage change. |
| Does the resistor pair track? | Characterize upper and lower resistances over the assumed 25–85 °C excursion including post-solder drift. Compare selected pairs and ordinary stock. | Require 1.0000 ≤ R4/R5 ≤ 1.0005 including uncertainty. The smallest extra-stress headroom is only 0.223 mV. If the measurement uncertainty spans 1.140 V, classify the result as unresolved. |
| Is the supply lead model credible? | Compare PVIN directly across the nearest accessible input bypass pads and at J1. Record wiring length, lead impedance, probe method and bandwidth. | With 50 mΩ and 100 nH the burst peak is 14.61 V at 1 ns. A further 0.10 nH shared and 1 mΩ raise it to 15.98 V. Include startup and release. Neither number is a guaranteed upper bound. |
| Is copper loss acceptable? | Use separate current and voltage connections at 2.25 A and 0.25 A. Measure bank voltage at C10/C11 and A at J2. Record conductor and joint temperature. | Reject a drop above 15 mV. The stressed model gives 13.436 mV. TP1 is on the bank breakout, so a probe there can understate the drop from the capacitor pads. |
| Does the converter stay stable? | Compare analyzer injection with the electronic load held at a high level. Sweep input, temperature, preload, capacitor population and board-to-board variation. | Inspect all crossings and time-domain recovery. The averaged 80–90 kHz crossings come from two nominal estimates. Multiple segment crossings, a growing oscillation or a disagreement with the switching model need investigation. |

## Measurement discipline

Use J1 for input and J2/J3 for the two current paths. Keep voltage probes at TP1/TP2/TP3 with local returns. Check the voltage at the actual bank as well. Measure current rise, fall and duty cycle at the board, including the fixture. Capture at least 80 µs after the first edge. Check A against both 1.140 and 1.260 V, and B against its own pre-event mean with a ±25 mV limit. Record B absolute extrema as well.

For the AC comparison, inject a small perturbation at A without changing B’s current. Measure A and B against the same known AC current and de-embed the fixture. Check the transfer magnitude against 12.5 mΩ over 10 kHz–10 MHz. The drive-point curve at A has a different purpose. Check the 50–500 kHz range more finely and repeat near the measured peak. Preserve raw time stamps, calibration, rail temperatures and source settings. Report inconclusive results when uncertainty exceeds the claimed improvement.

The first procurement or build decision needs an independent review of input parasitics, bias-dependent passives, repetitive diode current, switch-node behavior, solder joints, P01 feasibility and exposed-pad via processing.
