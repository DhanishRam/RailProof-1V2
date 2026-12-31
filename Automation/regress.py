"""Run with Python 3.10+, NumPy and ngspice 41. Keep historical logs."""
from pathlib import Path
import sys, subprocess as sp,re,itertools,csv,datetime,shutil
import numpy as np
base=Path(__file__).resolve().parents[1]/'Simulation'
exe=str(Path(sys.argv[1]).resolve()) if len(sys.argv)>1 else 'ngspice_con.exe'
def export(path,rows):
 with path.open('w',newline='') as f:
  c=csv.DictWriter(f,fieldnames=rows[0]);c.writeheader();c.writerows(rows)
def run(decks):
 root=base/decks
 first='--post' in sys.argv
 out=next(p for p in sorted(root.glob('Run-*')) if p.is_dir()) if first else root/('Run-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
 out.mkdir(exist_ok=first)
 ext=out/'Detail';ext.mkdir(exist_ok=True)
 for f in root.glob('*.inc'):shutil.copyfile(f,ext/f.name)
 def solver(d,f):
  log=d/(f.stem+'.log')
  sp.run([exe,'-n','-b','-o',str(log),str(f.name)],cwd=d,check=True,stdout=sp.DEVNULL)
  if re.search(r'^(?:error|fatal|warning)|failed!|aborted',log.read_text(errors='replace'),re.M|re.I):raise RuntimeError(log)
 logs={}
 for f in sorted(root.glob('0*.cir')):
  if not first:
   for inc in root.glob('*.inc'):shutil.copyfile(inc,out/inc.name)
   shutil.copyfile(f,out/f.name);solver(out,f)
  logs[f.name[:2]]=(out/(f.stem+'.log')).read_text(errors='replace')
 def vals(s):return {k:float(v) for k,v in re.findall(r'^(\w+)\s*=\s*([\-+0-9.eE]+)',s,re.M)}
 def summarize(v,a,b):
  row=dict(A_pre_V=v[a+'_pre'],A_min_V=v[a+'_lo'],A_max_V=v[a+'_hi'],A_exc_mV=v[a+'_mv'],B_pre_V=v[b+'_pre'],B_min_V=v[b+'_lo'],B_max_V=v[b+'_hi'],B_exc_mV=v[b+'_mv'])
  for k,z in [('A',a),('B',b)]:
   if z+'_early' in v:row[k+'_dip300ns_mV']=round(1000*(v[z+'_pre']-v[z+'_early']),5)
  return dict(**row,A_pass=1.14<=row['A_min_V']<=row['A_max_V']<=1.26,B_pass=row['B_exc_mV']<=25)
 labels=['R0','R1','R2','E','R3','R4'];suffix='012e34'
 for k,name,ns in [('01','Pulse',zip(labels,suffix)),('03','Stress',[('R3 stressed','t'),('R3 stressed 2x source','soft')]),('05','Burst',[('R3','3'),('R3 root','cap'),('R4','4')])]:
  export(out/(name+'.csv'),[dict(Revision=r,**summarize(vals(logs[k]),'a'+j,'b'+j)) for r,j in ns])
 corners=[]
 for ln in logs['06'].splitlines():
  if not ln.startswith('CASE '):continue
  s,c,l,u,e,h,z,lo,hi,b=map(float,ln.split()[1:])
  corners.append(dict(source_RL=s,ceramic_C=c,all_ESL=l,bulk_uF=u,ESR_mohm=e,strip_R=1.3,edge_ns=50,peak_Hz=h,Zba_mohm=z,Amin_V=lo,Amax_V=hi,Bexc_mV=b,AB_pass=(lo>=1.14 and hi<=1.26 and b<=25),AC_above=z>12.5))
 assert len(set(tuple(list(x.values())[:5]) for x in corners))==32
 export(out/'CornerAudit.csv',corners)
 worst=max(corners,key=lambda x:x['Bexc_mV'])
 print(decks,worst,'AC flags',sum(x['AC_above'] for x in corners),flush=True)
 def custom(name,body):
  f=ext/(name+'.cir');f.write_text(body);solver(ext,f);return (ext/(name+'.log')).read_text(errors='replace')
 def wave(name,head,cmd,vs):
  text=head+'\n.control\nset wr_singlescale\nset numdgt=10\n'+cmd+'\nwrdata wave.txt '+vs+'\nquit\n.endc\n.end\n'
  custom(name,text);arr=np.loadtxt(ext/'wave.txt');(ext/'wave.txt').unlink()
  return arr
 orig=lambda k:next(root.glob(k+'_*.cir')).read_text()
 data=wave('ACscan',orig('02').split('.ac dec')[0],'ac dec 200 10k 10Meg',' '.join(f'mag(v({s}{j}))' for s in 'ab' for j in suffix))
 F=data[:,0];data[:,1:]*=1000
 np.savetxt(out/'Impedances.csv',data,delimiter=',',header='Hz,'+','.join(s+'_'+r+'_mohm' for s in ['Zaa','Zba'] for r in labels),comments='',fmt='%.9g')
 ac=[]
 for i,r in enumerate(labels):
  for port in [0,1]:
   z=data[:,1+i+port*6];m=z.argmax();f=F[m];hits=[]
   for j in np.where(np.diff(z>12.5))[0]:hits.append(round(F[j]+(12.5-z[j])*(F[j+1]-F[j])/(z[j+1]-z[j]),2))
   ac.append(dict(Revision=r,Path=['Zaa','Zba'][port],Peak_mohm=z[m],Frequency_Hz=round(f,3),above_screen=z[m]>12.5,crossings_Hz=' '.join(map(str,hits))))
 export(out/'AC.csv',ac)
 s=orig('05')
 for r,period in [('Burst',5.2e-6),('R4peak',1/ac[-1]['Frequency_Hz'])]:
  data=wave(r,s.split('.tran')[0].replace('5.2u',str(period)),'tran 2n 80u 0 2n','v(a3) v(acap) v(a4) v(b3) v(bcap) v(b4)')
  time=data[:,0]*1e6
  baseline=data[(time>=.2)&(time<=.9),1:].mean(axis=0)
  data[:,1:]=(data[:,1:]-baseline)*1000;data[:,0]=time
  np.savetxt(out/(r+'Traces.csv'),data[::4],delimiter=',',header='us,A3_mV,Aroot_mV,A4_mV,B3_mV,Broot_mV,B4_mV',comments='',fmt='%.8g')
  if r!='Burst':
   v=vals(custom('AtPeak',s.replace('5.2u',str(period))))
   export(out/'AtPeak.csv',[dict(Revision=rr,Period_s=period,**summarize(v,'a'+q,'b'+q)) for rr,q in [('R3','3'),('R3 root','cap'),('R4','4')]])
 d=orig('04').split('.dc ')[0]+'\n.dc Vbus 1.18 1.22 0.01\n'+''.join(f'.meas dc {n}{j} find v({n}{j}) at=1.2\n' for j in '123e' for n in ['a','b','root'])+'.end\n'
 v=vals(custom('DCboth',d))
 param={k:float(val) for k,val in re.findall(r'(\w+)=([\d.]+)(?=\s)',(root/'rail.inc').read_text())}
 rho=17.24*1.25/35;dc=[]
 for r,j in zip(labels,'112e33'):
  aw,bw={'1':(4,2),'2':(4,2),'e':(3.2,1.2),'3':(6,2)}[j]
  for port,amps,width in [('A',2.25,aw),('B',.25,bw)]:
   squares=param[('end' if j=='1' else 'full')+port+'mm']/width
   pred=rho*(squares*amps+(2.5*param['trunkmm']/4 if j=='1' else 0))
   drop=1000*(v['root'+j]-v[port.lower()+j]);assert abs(pred-drop)<.001
   dc.append(dict(Revision=r,port=port,Vbank=v['root'+j],Vload=v[port.lower()+j],drop_mV=round(drop,5),calculated_mV=round(pred,5),A_pass=(drop<=15 if port=='A' else '')))
 export(out/'DC.csv',dc)
 head=orig('06').split('.control')[0];fine=[]
 for frac in (1,.90,.95,.98,1.02,1.05,1.1):
  h=worst['peak_Hz']*frac
  params='.param portK={source_RL} capK={ceramic_C} eslK={all_ESL} bulkC={bulk_uF}u bulkR={ESR_mohm}m'.format(**worst)+f' tcycle={1/h:.12g}'
  body=re.sub(r'\.param portK=.*',params,head)+'.tran 1n 80u 0 1n\n'+''.join(f'.meas tran {n}_{k} {op} v({n}) from={t1} to={t2}\n' for n in 'ab' for k,op,t1,t2 in [('pre','avg','0.2u','.9u'),('lo','min','1u','80u'),('hi','max','1u','80u')])+".end\n"
  v=vals(custom('Refine'+str(round(100*frac)),body))
  for n in 'ab':v[n+'_mv']=1000*max(v[n+'_pre']-v[n+'_lo'],v[n+'_hi']-v[n+'_pre'])
  fine.append(dict(frequency_Hz=h,step_ns=1,**summarize(v,'a','b')))
 export(out/'Refinement.csv',fine)
 print('complete',out,flush=True)
if __name__=='__main__':
 for d in ['Reference','AsRouted']:run(d)
