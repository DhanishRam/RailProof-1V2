* Optional passive R4 load for a separate switching-regulator schematic.
* Include both rail.inc and board-load.inc. Connect root after the buck inductor.
* Keep the buck's local output bank and feedback. Remove any original test load.
* Example instance: Xboard vout va vb RPBoard startT=2m
* Choose startT so the output is settled by startT/2, when preload ramps begin.
* Extend stop time by at least 80 us after startT.
* Delete the Xpoly line when comparing against R3.
.subckt RPBoard root a b params: startT=2m repeatT=5.2u slopeT=100n
Xpcb root a b Branches wa={wideA} wb={widthB}
Xpoly b Extra
Ipreload a 0 PWL(0 0 {startT*0.5} 0 {startT*0.6} 0.25)
Iquiet b 0 PWL(0 0 {startT*0.5} 0 {startT*0.6} 0.25)
Iburst a 0 PULSE(0 2 {startT} {slopeT} {slopeT} {repeatT/2-slopeT} {repeatT})
.ends RPBoard
