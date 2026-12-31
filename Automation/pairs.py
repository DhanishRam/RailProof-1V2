"""Direct ngspice checks of a ratio-selected pair at the lower setpoint and a stressed repetition rate."""
from pathlib import Path
import re,sys,csv,subprocess,itertools,shutil
src=Path(sys.argv[2]); d=Path(sys.argv[3]);d.mkdir(parents=True,exist_ok=False)
s=(src/'lower_100_1000ps.cir').read_text()
shutil.copyfile(src/'rail.inc',d/'rail.inc')
a=[]
oriented='--oriented' in sys.argv
def run(k,c,r,c2,r2,f,step):
 # P01 places the larger measured resistor in the upper arm. Compare with symmetric matching alone.
 v=.594*(1+(1 if oriented else .9995))-1.2*.003-30e-9*4990*1.0011
 u=re.sub(r'Vbus bus 0 .*',f'Vbus bus 0 {v:.12g}',s)
 u=re.sub(r'\.param capA=.*',f'.param capA={c}u esrA={r}m',u)
 u=re.sub(r'bulkC=.*',f'bulkC={c2}u bulkR={r2}m tcycle={.001/f:.12g}',u)
 u=u.replace('.tran 1n 80u 0 1n',f'.tran {step}n 80u 0 {step}n')
 (d/(k+'.cir')).write_text(u)
 subprocess.run([sys.argv[1],'-n','-b','-o',k+'.log',k+'.cir'],check=True,cwd=d,stdout=subprocess.DEVNULL)
 log=(d/(k+'.log')).read_text(errors='replace')
 assert not re.search(r'failed!|aborted|^(fatal|warning|error)',log,re.I|re.M)
 y={k:float(b) for k,b in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',log,re.M)}
 a.append(dict(case=k,f_kHz=f,C15_uF=c,ESR15_mohm=r,C14_uF=c2,ESR14_mohm=r2,dt_ns=step,vsource=v,**y,margin_mV=(y['a_lo']-1.14)*1000,B_mV=1000*max(y['b_hi']-y['b_pre'],y['b_pre']-y['b_lo'])))
for j,(c,r,c2,r2) in enumerate(itertools.product([80,120],[10,25],[80,120],[10,25])):
 run('Mix%02d'%j,c,r,c2,r2,120,1)
worst=min(a,key=lambda z:z['a_lo'])
print(worst,flush=True)
for f in [90,100,105,110,115,120,125,130,135,140,150]+([108,109,111,112,113,114] if oriented else []):
 run('Check'+str(f),worst['C15_uF'],worst['ESR15_mohm'],worst['C14_uF'],worst['ESR14_mohm'],f,.5 if f==120 else 1)
with (d/'Selected.csv').open('w',newline='') as fh:
 w=csv.DictWriter(fh,fieldnames=a[0]);w.writeheader();w.writerows(a)
print(min(a,key=lambda z:z['a_lo']))
