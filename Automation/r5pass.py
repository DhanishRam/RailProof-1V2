"""Run R5 ngspice studies using ngspice_con.exe and a new destination."""
from pathlib import Path
import csv,re,sys,subprocess,shutil,itertools
import numpy as np
base=Path(__file__).resolve().parents[1]/'Simulation'
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=False)
shutil.copyfile(base/'Converter/rail.inc',out/'rail.inc')
def table(f,rows):
 with (out/(f+'.csv')).open('w',newline='') as file:
  w=csv.DictWriter(file,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def run(tag,body):
 deck=out/(tag+'.cir')
 deck.write_text('RailProof R5 / '+tag+' / A steps 0.25 to 2.25 A, B 0.25 A\n.include rail.inc\n.options reltol=1e-6\n'+body+'\n.end\n')
 subprocess.run([sys.argv[1],'-n','-b','-o',tag+'.log',deck.name],cwd=out,stdout=subprocess.DEVNULL,check=True)
 s=(out/(tag+'.log')).read_text(errors='replace')
 assert not re.search(r'aborted|failed!|^(fatal|warning|error)',s,re.M|re.I),tag
 return s
def meas(s):return {k:float(v) for k,v in re.findall(r'^(\w+)\s*=\s*([0-9.eE+-]+)',s,re.M)}
def net(kind='Access',a=100,ea=25,cb=66,cl=7,hot=1,p=1,es=1,b=100,eb=25,edge=100,period=5.2e-6,event='burst',vbus=1.2):
 v=f'Vbus bus 0 {vbus}\nXp bus root Port rsval={{rs0*{p}}} lsval={{ls0*{p}}} cmul={cb/66} emul={es}\n'
 if kind=='Strips':
  v+=f'Xlines root a b Branches wa=6 wb=2 kR={hot} kC={cl/7} kE={es}\n'
 else:
  v+=f"""Xlink root split Strip dist=2.35 wid=4.5 rmult={hot}
XfanA split af Strip dist=.95 wid=2.5 rmult={hot}
XfanB split bf Strip dist=3.90 wid=1.05 rmult={hot}
XfeedA af a Strip dist=39 wid=6 rmult={hot}
XfeedB bf b Strip dist=39 wid=2 rmult={hot}
"""
  for n in 'ab':
   v+=f'Rc{n} {n} q{n} 4m\nLc{n} q{n} s{n} {(1.4 if kind=="LongMount" else .8)*es}n\nCc{n} s{n} 0 {cl}u\n'
 for n,c,r in [('a',a,ea),('b',b,eb)]:
  v+=f'Rb{n} {n} r{n} {r}m\nLb{n} r{n} t{n} {(1.8 if kind=="LongMount" else 1)*es}n\nCb{n} t{n} 0 {c}u\n'
 if event=='dc':return v+'Ia a 0 2.25\nIb b 0 .25\n'
 length=1e-5 if event=='pulse' else period/2-edge*1e-9
 return v+f'Ia a 0 DC .25 AC 1 PULSE(.25 2.25 1u {edge}n {edge}n {length} {1 if event=="pulse" else period})\nIb b 0 .25\n'
def transient(name,step=2,trace=False,**kw):
 end=25 if kw.get('event')=='pulse' else 80
 cmd=f'tran {step}n {end}u 0 {step}n\n'
 for n in 'ab':
  for what,op,start,stop in [('pre','avg','.2u','.9u'),('lo','min','1u',f'{end}u'),('hi','max','1u',f'{end}u'),('early','min','1u','1.3u')]:
   cmd+=f'meas tran {n}{what} {op} v({n}) from={start} to={stop}\n'
  cmd+=f'meas tran {n}rms rms i(lb{n}) from=1u to={end}u\n'
 if trace:cmd+=f"set wr_singlescale\nwrdata {name}.dat v(a) v(b) v(root)\n"
 v=meas(run(name,net(**kw)+'.control\nset numdgt=11\n'+cmd+'quit\n.endc\n'))
 for n in 'ab':
  v[n+'_mV']=1000*max(v[n+'pre']-v[n+'lo'],v[n+'hi']-v[n+'pre'])
  v[n+'_dip300_mV']=1000*(v[n+'pre']-v[n+'early'])
 return dict(case=name,**v)
def ac(name,**kw):
 run(name,net(**kw)+'.control\nset numdgt=11\nset wr_singlescale\nac dec 200 10k 10Meg\nwrdata '+name+'.dat mag(v(a)) mag(v(b))\nquit\n.endc')
 raw=np.loadtxt(out/(name+'.dat'));f=raw[:,0];z=raw[:,2]*1000
 cross=np.nonzero(np.diff(z>12.5))[0]
 return dict(case=name,Peak_mohm=max(z),Hz=f[z.argmax()],self_mohm=max(raw[:,1])*1e3,self_Hz=f[raw[:,1].argmax()],crossings_Hz=' '.join(map(str,f[cross])))
rows=[];acrows=[];dc=[]
for kind in ('Strips','Access','LongMount'):
 rows.append(transient('01_'+kind,1,True,kind=kind,event='pulse'))
 acrows.append(ac('02_'+kind,kind=kind))
 for p in (1,2):
  rows.append(transient(f'03_{kind}_{p}',1,kind=kind,event='pulse',edge=50,p=p,hot=1.3,cb=46.2,cl=4.9,es=1.5))
 for hot in (1,1.3):
  v=meas(run(f'04_{kind}_{hot}',net(kind=kind,event='dc',hot=hot)+'.dc Vbus 1.18 1.22 .01\n'+''.join(f'.meas dc {n} find v({n}) at=1.2\n' for n in ['root','a','b'])))
  pred=17.24*1.25/35*hot*(2.25*6.5+(0 if kind=='Strips' else 2.25*.95/2.5+2.50*2.35/4.5))
  drop=(v['root']-v['a'])*1000
  assert abs(pred-drop)<.002
  dc.append(dict(case=kind,Rscale=hot,A_mV=drop,B_mV=1000*(v['root']-v['b']),A_calc_mV=pred))
 rows.append(transient('05_'+kind,2,True,kind=kind))
 rows.append(transient('05_'+kind+'_Peak',2,kind=kind,period=1/acrows[-1]['Hz']))
table('Events',rows);table('AC',acrows);table('DC',dc)
print(acrows,dc,flush=True)
