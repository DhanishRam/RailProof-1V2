* RailProof | simulation-only passive model. All lengths in mm except copper in um.
* Edit this block after measuring the Altium artwork. Re-run all four analyses.
* Source model is an assumed port impedance, not the LTC3605A switching model.
.param copper=35 gapmm=0.15 returnK=1.25
.param trunkmm=32 endAmm=8 endBmm=8 fullAmm=39 fullBmm=39
.param widthA=4 widthB=2 wideA=6 eqA=3.2 eqB=1.2
.param rs0=3m ls0=8n
.param Cmain=66u Rmain=2m Lmain=0.5n
.param Cpad=7u Rpad=4m Lpad=0.8n
.param Cextra=100u Rextra=25m Lextra=1n
* 17.24 mOhm um for the outward copper. returnK is a sensitivity assumption.
* L is a wide-strip / close-plane loop estimate, not a field extraction.
.subckt Strip first last params: dist=40 wid=4 rmult=1 lmult=1
Rfoil first x {17.24m*returnK*dist*rmult/(copper*wid)}
Lloop x last {1.25663706n*gapmm*dist*lmult/wid}
.ends Strip

* Each instance has its own independent source path and fixed output bank.
.subckt Port src root params: rsval=3m lsval=8n cmul=1 emul=1
Rsource src nr {rsval}
Lsource nr root {lsval}
Rm root m1 {Rmain}
Lm m1 m2 {Lmain*emul}
Cm m2 0 {Cmain*cmul}
.ends Port

.subckt LocalCap node params: cmul=1 emul=1
Rc node cp1 {Rpad}
Lc cp1 cp2 {Lpad*emul}
Cc cp2 0 {Cpad*cmul}
.ends LocalCap

* Optional bulk cap. Rextra and Lextra are assumed constant for the sweep.
.subckt Extra node
Rex node ex1 {Rextra}
Lex ex1 ex2 {Lextra}
Cex ex2 0 {Cextra}
.ends Extra

* R0 and R1 share a strip. Only the location of the A capacitor changes.
.subckt CommonPath root a b
Xt root split Strip dist={trunkmm} wid={widthA}
Xa split a Strip dist={endAmm} wid={widthA}
Xb split b Strip dist={endBmm} wid={widthB}
Xcb b LocalCap
.ends CommonPath

* R2, R3 and the area control have separate positive feeds over continuous GND.
.subckt Branches root a b params: wa=4 wb=2 kR=1 kL=1 kC=1 kE=1
Xa root a Strip dist={fullAmm} wid={wa} rmult={kR} lmult={kL}
Xb root b Strip dist={fullBmm} wid={wb} rmult={kR} lmult={kL}
Xca a LocalCap cmul={kC} emul={kE}
Xcb b LocalCap cmul={kC} emul={kE}
.ends Branches

* R5 uses the same bank, split strips, ceramic pair and B polymer.
* Include bank access and an additional A polymer, C15.
.subckt Routed5 root a b
Xlink root split Strip dist=2.35 wid=4.5
XfanA split af Strip dist=0.95 wid=2.5
XfanB split bf Strip dist=3.90 wid=1.05
XfeedA af a Strip dist=39 wid=6
XfeedB bf b Strip dist=39 wid=2
Xca a LocalCap
Xcb b LocalCap
XpolyA a Extra
.ends Routed5
