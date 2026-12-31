* Nominal networks. One ideal supply feeds independent source impedances.
* The current sources apply a 1 A AC test or a trapezoidal time-domain pulse.
Vbus bus 0 1.2
.subckt Loads a b
Ia a 0 DC 0.25 AC 1 PULSE(0.25 2.25 1u {edgeT} {edgeT} 10u 40u)
Ib b 0 0.25
.ends Loads

* R0 | A cap at root, common feed
Xp0 bus root0 Port rsval={rs0} lsval={ls0}
Xroute0 root0 a0 b0 CommonPath
Xcap0 root0 LocalCap
Xload0 a0 b0 Loads
* R1 | A cap at A, common feed
Xp1 bus root1 Port rsval={rs0} lsval={ls0}
Xroute1 root1 a1 b1 CommonPath
Xcap1 a1 LocalCap
Xload1 a1 b1 Loads
* R2 | Split at root, unchanged trace widths
Xp2 bus root2 Port rsval={rs0} lsval={ls0}
Xroute2 root2 a2 b2 Branches wa={widthA} wb={widthB}
Xload2 a2 b2 Loads
* R3 | Widen the A path only
Xp3 bus root3 Port rsval={rs0} lsval={ls0}
Xroute3 root3 a3 b3 Branches wa={wideA} wb={widthB}
Xload3 a3 b3 Loads
* E | Equal nominal positive strip area to R1, narrower split branches
Xpe bus roote Port rsval={rs0} lsval={ls0}
Xroutee roote ae be Branches wa={eqA} wb={eqB}
Xloade ae be Loads
* R4 | R3 plus one bulk capacitor at B
Xp4 bus root4 Port rsval={rs0} lsval={ls0}
Xroute4 root4 a4 b4 Branches wa={wideA} wb={widthB}
Xload4 a4 b4 Loads
Xextra4 b4 Extra
