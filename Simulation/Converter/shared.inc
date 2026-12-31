* U1 order follows ADI PowerProducts/LTC3605A.asy in LTspice 26 (Value2 LTC3605)
.lib LTC3605.sub
.lib standard.dio
V1 supply 0 12
Rline supply cable 50m
Lline cable pad 100n
Lshared pad in 0.1n Rser=1m
Cin1 pad 0 8u Rser=4m Lser=1.2n
Cin2 pad 0 8u Rser=4m Lser=1.2n
C16 pad 0 85n Rser=25m Lser=0.55n
C17 pad 0 85n Rser=25m Lser=0.55n
C18 pad 0 85n Rser=25m Lser=0.55n
C19 pad 0 85n Rser=25m Lser=0.55n
R1 in svin 10
C3 svin 0 100n
D1 vcc boot CMDSH2-3
C4 boot sw 100n Rser=25m
C5 vcc 0 2.2u Rser=10m
R2 rt 0 162k
C6 ss 0 1n
R3 ith comp 12k
C7 comp 0 330p
C8 ith 0 10p
R4 vout fb 4.99k
R5 fb 0 4.99k
C9 vout fb 47p
R6 vcc pg 100k
XU1 rt 0 vcc fb ss ith in pg vout 0 sw sw sw sw sw sw in in svin boot vcc 0 clk 0 LTC3605
L1 sw vout 680n Rser=5.5m
C10 vout 0 33u Rser=4m Lser=1n
C11 vout 0 33u Rser=4m Lser=1n
.options plotwinsize=0


