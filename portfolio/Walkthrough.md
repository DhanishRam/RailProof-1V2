# Four decisions behind R5

[Overview](../README.md) · [Altium gallery](Gallery.md) · [Plots](../Reports/Traces-R5.pdf)

## 1. Test a burst after the single step

R3 passed a single event but crossed 25 mV under repeated excitation. Compare R3 in [Pulse.csv](../Simulation/AsRouted/Run-20261231-184740/Pulse.csv) and [Burst.csv](../Simulation/AsRouted/Run-20261231-184740/Burst.csv). The quiet load draws 250 mA in both trials.

## 2. Change one capacitor location

Compare R3 root and R4 in the burst table. Moving the polymer to B reduces coupling from 18.13 to 15.08 mV. R5 then adds storage at A and widens the bank connection. Its 9.93 mV result combines both changes.

## 3. Check geometry outside the netlist

The feeds carry the same net. A downstream copper bridge would defeat the experiment while preserving electrical connectivity. Compare the [routing](Gallery.md#split-feeds) with the [artwork checks](../Manufacturing/CAM/Review.txt). The ground plane must remain continuous under both feeds.

## 4. Find where the model fails

Compare [initial tolerance](../Simulation/R5/Corners/Setpoint.csv), [extra losses](../Simulation/R5/Budget/Frequency.csv) and [selected pairs](../Simulation/R5/P01/Selected.csv). The frequency sets differ. The narrowest passing margin is only 223 µV. See the [validation plan](../Reports/Validation-plan.md).
