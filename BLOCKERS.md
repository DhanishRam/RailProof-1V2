# Open risks before fabrication

[Overview](README.md) · [Validation plan](Reports/Validation-plan.md)

| Risk | Evidence | Required check |
|---|---|---|
| Divider drift | [Nine supplemental misses](Simulation/R5/Budget/Frequency.csv) | Verify [P01](Manufacturing/Pairing.md) across temperature and after reflow. |
| Shared input inductance | [16.47 V startup peak](Simulation/Converter/Switching.csv) | Measure PVIN at U1 with the intended leads and a short return. |
| Control loop | [Injection results](Simulation/Converter/loop-summary.txt) | Verify crossover and stability across load, bias and temperature. |
| Assembly and heat | [Drawings](Manufacturing/R5-drawings.pdf) | Review capped vias, paste and clearances. Characterize losses at 2.50 A. |

None of these checks has been demonstrated on hardware.
