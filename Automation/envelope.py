"""Probe additional load repetition rates for the minimum-A case, outside the original acceptance matrix."""
from pathlib import Path
import sys,re,subprocess,csv
d=Path(sys.argv[2])
s=(d/'lower_100_1000ps.cir').read_text()
rows=[]
for k in [60,70,75,80,90,100,120,140,160,180,192.3077,210,250,300,400,500]:
 tag='Frequency'+str(round(k,2))
 deck=re.sub('tcycle=[0-9.eE+-]+',f'tcycle={.001/k:.12g}',s)
 (d/(tag+'.cir')).write_text(deck)
 subprocess.run([sys.argv[1],'-n','-b','-o',tag+'.log',tag+'.cir'],check=True,cwd=d,stdout=subprocess.DEVNULL)
 log=(d/(tag+'.log')).read_text(errors='replace')
 assert not re.search(r'failed!|aborted|^(fatal|warning|error)',log,re.I|re.M)
 v={a:float(b) for a,b in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',log,re.M)}
 setpoint=float(re.search(r'Vbus bus 0 (\S+)',deck)[1])
 raw=v['a_lo']-setpoint
 init=raw+.594*(1+.9995/1.0005)
 # A separate optional ratio selection at operating temperature. No change to the nominal setpoint.
 matched=raw+.594*(1+.9995)-.003*1.2-30e-9*4990*1.0011
 rows.append(dict(f_kHz=k,Amin_with_initial_tolerance_V=init,Amin_extra_stress_V=v['a_lo'],Amin_matched_extra_stress_V=matched,B_mV=1e3*max(v['b_pre']-v['b_lo'],v['b_hi']-v['b_pre'])))
with (d/'Frequency.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(min(rows,key=lambda x:x['Amin_extra_stress_V']),len([1 for x in rows if x['Amin_extra_stress_V']<1.14]))
