"""Run the 32 cases for each network, then vary the two polymer parts independently."""
from pathlib import Path
import re,sys,csv,shutil,subprocess,itertools
out=Path(sys.argv[2])
out.mkdir(exist_ok=False,parents=True)
base=Path(__file__).resolve().parents[1]/'Simulation'
shutil.copyfile(base/'Converter/rail.inc',out/'rail.inc')
def table(f,rows):
 with (out/(f+'.csv')).open('w',newline='') as file:
  w=csv.DictWriter(file,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def run(tag,s):
 (out/(tag+'.cir')).write_text(s)
 subprocess.run([sys.argv[1],'-n','-b','-o',tag+'.log',tag+'.cir'],cwd=out,check=True,stdout=subprocess.DEVNULL)
 log=(out/(tag+'.log')).read_text(errors='replace')
 assert not re.search(r'failed!|aborted|^(fatal|warning|error)',log,re.M|re.I),tag
 return log
template=(base/'AsRouted/06_corners.cir').read_text().replace('R4 corner','R5 corner')
bounds=[]
for kind in ('Strips','Access','LongMount','Independent'):
 s=template
 if kind!='Strips':
  s=re.sub('Xr root.*','''Xlink root split Strip dist=2.35 wid=4.5 rmult=1.3
XfanA split af Strip dist=.95 wid=2.5 rmult=1.3
XfanB split bf Strip dist=3.90 wid=1.05 rmult=1.3
XfeedA af a Strip dist=39 wid=6 rmult=1.3
XfeedB bf b Strip dist=39 wid=2 rmult=1.3
Xca a LocalCap cmul={capK} emul={eslK}
Xcb b LocalCap cmul={capK} emul={eslK}''',s)
 if kind in ['LongMount','Independent']:
  s=s.replace('eslK}', 'eslK*1.75}').replace('Lextra*eslK*1.75','1.8n*eslK').replace('Xp bus root Port rsval={rs0*portK} lsval={ls0*portK} cmul={capK} emul={eslK*1.75}','Xp bus root Port rsval={rs0*portK} lsval={ls0*portK} cmul={capK} emul={eslK}')
 s=s.replace('Ia a 0','Radd a ax {bulkR}\nLadd ax ay '+('{1.8n*eslK}' if kind in ['LongMount','Independent'] else '{Lextra*eslK}')+'\nCadd ay 0 {bulkC}\nIa a 0')
 s=s.replace('set numdgt=8','set numdgt=10').replace('echo CASE','meas tran blo min v(b) from=1u to=80u\n          meas tran bhi max v(b) from=1u to=80u\n          echo CASE').replace('$&excursion','$&excursion $&blo $&bhi $&vpre')
 if kind=='Independent':
  s=s.replace('.param portK','.param capA=100u esrA=25m\n.param portK').replace('Radd a ax {bulkR}','Radd a ax {esrA}').replace('Cadd ay 0 {bulkC}','Cadd ay 0 {capA}').replace('foreach src','foreach acase 80 120\nforeach ar 10 25\nforeach src').replace('alterparam portK','alterparam capA = $acase*1e-6\n          alterparam esrA = $ar*1e-3\n          alterparam portK').replace('echo CASE','echo CASE $acase $ar').replace('quit\n.endc','end\nend\nquit\n.endc')
 log=run('06_'+kind,s)
 rows=[]
 for l in log.splitlines():
  if not l.startswith('CASE '):continue
  items=list(map(float,l.split()[1:]))
  p,c,e,b,rb,h,z,lo,hi,exc,blo,bhi,bpre=items[-13:]
  ca,ra=items[:2] if kind=='Independent' else [b,rb]
  rows.append(dict(source=p,ceramic=c,esl=e,C14_uF=b,C14_mohm=rb,C15_uF=ca,C15_mohm=ra,peak_Hz=h,Z_mohm=z,A_min=lo,A_max=hi,B_mV=exc,B_min=blo,B_max=bhi,B_mean=bpre,AC_ok=z<=12.5,AB_ok=lo>=1.14 and hi<=1.26 and exc<=25))
 assert len({tuple(list(r.values())[:7]) for r in rows})==(128 if kind=='Independent' else 32)
 table(kind,rows)
 for tol in [.01,.001,.0005,.0011]:
  bot=.594*(1+(1-tol)/(1+tol));top=.606*(1+(1+tol)/(1-tol))
  low=[r['A_min']+bot-1.2 for r in rows];high=[r['A_max']+top-1.2 for r in rows]
  bounds.append(dict(model=kind,divider_pct=100*tol,Vlow=bot,Vhigh=top,Amin=min(low),Amax=max(high),low_miss=sum(x<1.14 for x in low),high_miss=sum(x>1.26 for x in high),N=len(rows),Bworst_mV=max(r['B_mV'] for r in rows),Zworst_mohm=max(r['Z_mohm'] for r in rows),transient_miss=sum(not r['AB_ok'] for r in rows),AC_miss=sum(not r['AC_ok'] for r in rows)))
 table('Setpoint',bounds)
 print(bounds[-2],flush=True)
 if kind=='Independent':continue
 worst=max(rows,key=lambda x:x['B_mV'])
 head=s.split('.control')[0]
 fine=[]
 for fraction in [1,.90,.95,.98,1.02,1.05,1.10]:
  h=worst['peak_Hz']*fraction
  par='.param portK={source} capK={ceramic} eslK={esl} bulkC={C14_uF}u bulkR={C14_mohm}m'.format(**worst)+f' tcycle={1/h:.12g}'
  body=re.sub(r'\.param portK=.*',par,head)+'.tran 1n 80u 0 1n\n'+''.join(f'.meas tran {n}_{k} {op} v({n}) from={t1} to={t2}\n' for n in 'ab' for k,op,t1,t2 in [('pre','avg','0.2u','.9u'),('lo','min','1u','80u'),('hi','max','1u','80u')])+".end\n"
  log=run('Refine'+kind+str(round(fraction*100)),body)
  v={k:float(val) for k,val in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',log,re.M)}
  fine.append(dict(Hz=h,step_ns=1,**v,B_mV=1000*max(v['b_pre']-v['b_lo'],v['b_hi']-v['b_pre'])))
 table(kind+'Fine',fine)
