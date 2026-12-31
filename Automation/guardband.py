"""Additional passive R4 sensitivity. Separate from the 32 fixed test cases.
Usage: python guardband.py path/to/ngspice_con.exe new_output_directory
"""
from pathlib import Path
import csv,sys,subprocess,re,shutil
base=Path(__file__).resolve().parents[1]/'Simulation'/'AsRouted'
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=False)
shutil.copyfile(base/'rail.inc',dest/'rail.inc')
cases=[
 # case, bank, local, source factor, strip factor, bulk capacitance, edge, bulk ESR
 ('Nominal',66,7,1,1,100,100,25),
 ('TypicalLocal',66,10,1,1,100,100,25),
 ('LowBank',46.2,7,1,1,100,100,25),
 ('HighBank',94,10,1,1,100,100,25),
 ('LowBoth',46.2,4.9,2,1.3,80,50,25),
 ('LargeLocal',46.2,10,2,1.3,80,50,25),
 ('LowESR',46.2,4.9,2,1.3,80,50,10),
 ('LargeBank',94,10,2,1.3,120,50,25),
]
rows=[]
for tag,cb,cl,scale,rf,bulk,ns,esr in cases:
    deck=f"""R4 {tag} / L1 strip plus access / extra sensitivity
.include rail.inc
.param period=5.2u
.options reltol=1e-6
Vbus bus 0 1.2
Xp bus root Port rsval={{rs0*{scale}}} lsval={{ls0*{scale}}} cmul={cb/66:.10f}
Xstart root split Strip dist=2.35 wid=3.15 rmult={rf}
XfanA split af Strip dist=0.95 wid=1.05 rmult={rf}
XfanB split bf Strip dist=3.90 wid=1.05 rmult={rf}
Xalong af a Strip dist=39 wid=6 rmult={rf}
Xblong bf b Strip dist=39 wid=2 rmult={rf}
XcerA a LocalCap cmul={cl/7:.10f}
XcerB b LocalCap cmul={cl/7:.10f}
Rbulk b nx {esr}m
Lbulk nx ny 1n
Cbulk ny 0 {bulk}u
Ia a 0 DC 0.25 AC 1 PULSE(0.25 2.25 1u {ns}n {ns}n {{period/2-{ns}n}} {{period}})
Ib b 0 0.25
.control
set noaskquit
set numdgt=10
ac dec 200 50k 500k
let z=1000*mag(v(b))
meas ac peak max z
meas ac freq max_at z
let cycle=1/freq
alterparam period = $&cycle
reset
tran 1n 80u 0 1n
meas tran alo min v(a) from=1u to=80u
meas tran ahi max v(a) from=1u to=80u
meas tran pre avg v(b) from=0.2u to=0.9u
let delta=1000*abs(v(b)-pre)
meas tran bmv max delta from=1u to=80u
meas tran c14rms rms i(lbulk) from=1u to=80u
meas tran c12rms rms i(l.xcera.lc) from=1u to=80u
meas tran c13rms rms i(l.xcerb.lc) from=1u to=80u
meas tran bankrms rms i(l.xp.lm) from=1u to=80u
quit
.endc
.end
"""
    (dest/(tag+'.cir')).write_text(deck)
    subprocess.run([sys.argv[1],'-n','-b','-o',tag+'.log',tag+'.cir'],cwd=dest,check=True,stdout=subprocess.DEVNULL)
    log=(dest/(tag+'.log')).read_text(errors='replace')
    v={k:float(x) for k,x in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',log,re.M)}
    if re.search(r'failed!|aborted|^error',log,flags=re.M|re.I):raise RuntimeError(log[-1400:])
    rows.append(dict(case=tag,bank_uF=cb,local_uF=cl,source_scale=scale,strip_R_scale=rf,bulk_uF=bulk,edge_ns=ns,bulk_ESR_mohm=esr,
        peak_Hz=v['freq'],transfer_mohm=v['peak'],A_min_V=v['alo'],A_max_V=v['ahi'],B_exc_mV=v['bmv'],C14_rms_A=v['c14rms'],
        C12_rms_A=v['c12rms'],C13_rms_A=v['c13rms'],bank_rms_A=v['bankrms'],C14_ESR_mW=esr*v['c14rms']**2))
with (dest/'Bias.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
results=[]
for case in ['Strips','Launch','LongMount']:
    with (sorted(base.glob('Access-*'))[-1]/(case+'.csv')).open() as f:
        data=list(csv.DictReader(f))
    for tol in [.01,.001,0]:
        lo=.594*(1+(1-tol)/(1+tol))
        hi=.606*(1+(1+tol)/(1-tol))
        amin=[float(x['A_min_V'])+lo-1.2 for x in data]
        amax=[float(x['A_max_V'])+hi-1.2 for x in data]
        results.append(dict(network=case,divider_tolerance_percent=tol*100,reference_percent=1,source_min_V=lo,source_max_V=hi,
           worst_low_V=min(amin),worst_high_V=max(amax),low_misses=sum(x<1.14 for x in amin),high_misses=sum(x>1.26 for x in amax),runs=len(data)))
with (dest/'Setpoint.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(results[0]))
    w.writeheader()
    w.writerows(results)
print('Supplemental sensitivity tables in',dest)

