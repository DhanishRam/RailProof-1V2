# RailProof 1V2 · R5

**12 V to 1.2 V · Four-layer Altium PCB · LTC3605A · ngspice and LTspice**

[PCB screenshots](portfolio/Gallery.md) · [CAD files](Design/R5/) · [Schematic PDF](Design/R5/Outputs/Schematic%20Prints.PDF) · [Run the simulations](#reproduce-the-simulations) · [Verify results](verify.py)

| Assembly | Converter | Split feeds |
|---|---|---|
| [![Assembly in Altium Designer](portfolio/altium/R5/R5-01-Assembly.png)](portfolio/altium/R5/R5-01-Assembly.png) | [![Converter in perspective in Altium Designer](portfolio/altium/R5/R5-02-Converter.png)](portfolio/altium/R5/R5-02-Converter.png) | [![Split feeds in Altium Designer](portfolio/altium/R5/R5-03-Routing.png)](portfolio/altium/R5/R5-03-Routing.png) |

**How much does a 2 A load step disturb a second load on the same 1.2 V supply?** On the four-layer R5 layout, the simulated disturbance at the quiet port falls from **31.80 mV to 9.93 mV** during repeated pulses compared with R3.

> **Simulation only · Unbuilt.** The tested peak load is 2.50 A. A physical current rating remains unverified. Fabrication files are for review.

[Design walkthrough](portfolio/Walkthrough.md) · [Engineering report](Reports/Engineering-R5.pdf) · [Waveforms](Reports/Traces-R5.pdf) · [Open risks](BLOCKERS.md)

## Explore the board

[![Assembly in Altium Designer](portfolio/altium/R5/R5-01-Assembly.png)](portfolio/altium/R5/R5-01-Assembly.png)

J1 supplies the converter at left. The wide lower feed carries the pulsed load to J2. The narrow upper feed supplies J3, where the simulation measures coupling. [Explore seven Altium views](portfolio/Gallery.md) or [download the corner explorer](Reports/Corner-review.html) and open it locally to vary voltage assumptions.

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

[![Split feeds in Altium Designer](portfolio/altium/R5/R5-03-Routing.png)](portfolio/altium/R5/R5-03-Routing.png)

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

Run **python verify.py** with Python 3.10 or newer to check saved tables, contacts, links and screenshot files without a simulator.

For fresh simulations, start from the repository root in Windows PowerShell with Python 3.12 and NumPy. Set the executable paths for your installation. The first command runs the reference and routed controls plus R5. The second runs nine converter cases using your local LTspice library.

~~~powershell
& .\Automation\Run-Regression.ps1 -Python python.exe -Spice ngspice_con.exe
& .\Automation\Run-Regression.ps1 -Study Active -Python python.exe -LTspice "C:\path\to\LTspice.exe" -LTLibrary "$env:LOCALAPPDATA\LTspice\lib"
~~~

Tested with ngspice 41 and LTspice 26.2.1. The library needs sub/LTC3605.sub and cmp/standard.dio. Vendor models and binary raw files are excluded. Results go to new timestamped directories. The optional DC sheet solver in Automation/sheet.py also requires SciPy and Shapely 2. Earlier layouts are represented here by the simulation controls. The editable CAD is R5.



## Evidence and attribution

Altium Designer supplied the screenshots. The white bodies represent mechanical envelopes. The [design review](Reports/Design-review.md) separates CAD dimensions, manufacturer data and assumptions. [MotorGuard X F3](https://github.com/DhanishRam/motorguard-x-f3) informed the gallery and walkthrough structure.
