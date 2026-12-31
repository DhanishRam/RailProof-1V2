# RailProof 1V2 · Power integrity on a shared rail

**How much does a 2 A load step disturb a second load on the same 1.2 V supply?** On the four-layer R5 layout, the simulated disturbance at the quiet port falls from **31.80 mV to 9.93 mV** during repeated pulses compared with R3.

[Engineering report](Reports/Engineering-R5.pdf) · [Schematic](Design/R5/Outputs/Schematic%20Prints.PDF) · [Waveforms](Reports/Traces-R5.pdf) · [Altium project](Design/R5/RailProof-R5.PrjPcb)

![R5 mechanical rendering showing the converter on the left and load ports on the right](Manufacturing/R5-3D.png)

> **Simulation only.** The board is unbuilt. Mechanical bodies are dimensioned envelopes. Fabrication files are provided for design review.

## Why the capacitor location matters

A 12 V input feeds an LTC3605A buck converter operating near 1 MHz. Port A switches between 0.25 A and 2.25 A with 100 ns ramps while B draws 0.25 A. Both share the regulator and ground plane. The A and B feeds run 39 mm on L1 over L2 ground, with widths of 6 mm and 2 mm.

R3 passed the single pulse at B but failed the repeated burst. Moving the same 100 µF from the bank to B reduced the burst disturbance by another 3.05 mV. R5 adds storage at A and widens the bank connection, so the last comparison includes both changes.

| Routed model | Maximum B excursion, 5.2 µs period | 25 mV limit |
|---|---:|---|
| R3, local ceramics | 31.80 mV | Fail |
| R3, extra polymer at bank | 18.13 mV | Pass |
| R4, extra polymer at B | 15.08 mV | Pass |
| R5, polymers at A and B | 9.93 mV | Pass |

[Control data](Simulation/AsRouted/Run-20261231-184740/Burst.csv) · [R5 event data](Simulation/R5/Events/Events.csv) · [Placement study](Simulation/SiteStudy/study.txt)

![R5 PCB layout and separate positive feeds](Manufacturing/R5-2D.png)

## What passed and what remains open

| R5 simulation | Result | Criterion |
|---|---:|---:|
| [A voltage with initial tolerances, 128 combinations](Simulation/R5/Corners/Setpoint.csv) | 1.1446–1.2311 V | 1.140–1.260 V |
| [Transfer impedance, 32 strip cases](Simulation/R5/Corners/Strips.csv) | 7.112 mΩ peak | ≤12.5 mΩ |
| [Stressed DC drop to A](Reports/Design-review.md) | 13.436 mV | ≤15 mV |
| [Input burst peak, 1 ns step](Simulation/Converter/Switching.csv) | 16.752 V on R4 to 14.610 V on R5 | No specified limit |

Four 100 nF capacitors close to PVIN reduced overshoot above 12 V by 45%. With additional shared inductance, startup still reached 16.47 V. The extra temperature and regulation budget exposed [nine failures in 16 tests](Simulation/R5/Budget/Frequency.csv). A [selected divider pair](Manufacturing/Pairing.md) passed [33 follow-ups](Simulation/R5/P01/Selected.csv) with only 0.223 mV of minimum headroom. Tracking, thermal behavior and control-loop stability need [physical validation](Reports/Validation-plan.md).

## Review the hardware

Open the project under **Design/R5** in Altium Designer 26.12.2 with both local libraries present. The [compiler](Design/R5/Validation.txt) reported zero errors and two passive-path warnings. The [DRC](Design/R5/Outputs/Design%20Rule%20Check%20-%20RailProof-R5.drc) recorded zero violations and zero waivers. [All 93 contacts matched](Design/R5/Audit.txt) across 36 components and 14 nets.

- [Pin audit](Reports/U1-pin-audit.csv) · [Design calculations](Reports/Design-review.md) · [Stackup](Design/R5/layer-stack.txt)
- [Assembly drawings](Manufacturing/R5-drawings.pdf) · [BOM](Manufacturing/BOM.csv) · [Placement](Manufacturing/Pick-and-place.csv) · [CAM checks](Manufacturing/CAM/Review.txt)
- [Interactive corner explorer](Reports/Corner-review.html) — download and open locally in a browser.

## Reproduce the simulations

Run from the repository root in Windows PowerShell with Python 3.12 and NumPy. Set the executable paths for your installation. The first command runs the reference and routed controls plus R5. The second runs nine converter cases using your local LTspice library.

~~~powershell
& .\Automation\Run-Regression.ps1 -Python python.exe -Spice ngspice_con.exe
& .\Automation\Run-Regression.ps1 -Study Active -Python python.exe -LTspice "C:\path\to\LTspice.exe" -LTLibrary "$env:LOCALAPPDATA\LTspice\lib"
~~~

Tested with ngspice 41 and LTspice 26.2.1. The library needs sub/LTC3605.sub and cmp/standard.dio. Vendor models and binary raw files are excluded. Results go to new timestamped directories. The optional DC sheet solver in Automation/sheet.py also requires SciPy and Shapely 2. Earlier layouts are represented here by the simulation controls. The editable CAD is R5.

