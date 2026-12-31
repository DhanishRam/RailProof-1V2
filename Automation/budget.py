"""Two independent improvements. Refine limiting A at low and high setpoints, then match strip area in a virtual split control."""
from pathlib import Path
import shutil,subprocess,csv,sys,re
root=Path(__file__).resolve().parents[1]/'Simulation'
src=Path(sys.argv[2])
dest=Path(sys.argv[3])
dest.mkdir(exist_ok=False,parents=True)
shutil.copyfile(src/'rail.inc',dest/'rail.inc')
def get(f):
 return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def table(name,rows):
 with (dest/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def run(tag,s,stop):
 s+='\n'+''.join(f'.meas tran {n}_{k} {op} V({n}) from={t1} to={t2}\n' for n in 'ab' for k,op,t1,t2 in [('pre','avg','0.2u','.9u'),('lo','min','1u',stop),('hi','max','1u',stop)])+'.end\n'
 (dest/(tag+'.cir')).write_text(s)
 subprocess.run([sys.argv[1],'-n','-b','-o',tag+'.log',tag+'.cir'],cwd=dest,check=True,stdout=subprocess.DEVNULL)
 log=(dest/(tag+'.log')).read_text(errors='replace')
 assert not re.search(r'failed!|aborted|^(fatal|warning|error)',log,re.I|re.M)
 v={k:float(val) for k,val in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',log,re.M)}
 v['B_mV']=1000*max(v['b_pre']-v['b_lo'],v['b_hi']-v['b_pre'])
 return v
geo=get(root/'AsRouted/geometry.csv')
area=next(float(r['union_strip_mm2']) for r in geo if r['rev']=='R1')
k=area/(39*4.4)
compare=[]
for tag,scale in [('E',1),('Balanced',k),('R1',0)]:
 net='Xr root a b CommonPath\nXca a LocalCap' if not scale else 'Xr root a b Branches wa=%s wb=%s'%(3.2*scale,1.2*scale)
 s=f'''Strip area comparison / {tag}
.include rail.inc
.options reltol=1e-6
Vbus bus 0 1.2
Xp bus root Port rsval={{rs0}} lsval={{ls0}}
{net}
Ia a 0 PULSE(0.25 2.25 1u 100n 100n 10u 40u)
Ib b 0 0.25
.tran 1n 25u 0 1n'''
 res=run(tag,s,'25u')
 compare.append(dict(model=tag,A_mm=3.2*scale if scale else 4,B_mm=1.2*scale if scale else 2,area_mm2=39*4.4*scale if scale else area,**res))
table('Area',compare);print(compare,flush=True)
rows=get(src/'Independent.csv')
base=(src/'06_Independent.cir').read_text().split('.control')[0]
out=[]
for extreme,x in [('lower',min(rows,key=lambda r:float(r['A_min']))),('upper',max(rows,key=lambda r:float(r['A_max'])))]:
 for ns in [1,.5,.25]:
  for pct in ([90,95,98,100,102,105,110] if ns==1 else [100]):
   freq=float(x['peak_Hz'])*pct/100
   net=re.sub(r'\.param capA=.*','.param capA={C15_uF}u esrA={C15_mohm}m'.format(**x),base)
   net=re.sub(r'\.param portK=.*','.param portK={source} capK={ceramic} eslK={esl} bulkC={C14_uF}u bulkR={C14_mohm}m'.format(**x)+f' tcycle={1/freq:.13g}',net)
   tol=.0011
   # Extra DC-only allowance at a 12 V source. Some load effects can overlap the source model.
   drop=.003*1.2+30e-9*4990*(1+tol)
   vset=.594*(1+(1-tol)/(1+tol))-drop if extreme=='lower' else .606*(1+(1+tol)/(1-tol))+drop
   s=net.replace('Vbus bus 0 1.2','Vbus bus 0 %.12g'%vset)+f'.tran {ns}n 80u 0 {ns}n'
   tag=extreme+'_'+str(pct)+'_'+str(int(ns*1000))+'ps'
   v=run(tag,s,'80u')
   out.append(dict(test=tag,source_V=vset,Hz=freq,dt_ns=ns,**v,headroom_mV=1000*min(v['a_lo']-1.14,1.26-v['a_hi'])))
table('Worst',out);print(min(out,key=lambda x:x['headroom_mV']))
