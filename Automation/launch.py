"""Access copper sensitivity, plus absolute B levels for the original strip screen."""
from design import *
import subprocess, shutil, datetime, re
root=BASE/'Simulation/AsRouted'
dest=root/('Access-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
dest.mkdir()
for case in ['Strips','Launch','LongMount']:
 # x27.65 to 30, y16 to 16.95, y20.1 to 24. Upper envelopes for spreading.
 rail=(root/'rail.inc').read_text()
 s=(root/'06_corners.cir').read_text()
 if case!='Strips':
  s=s.replace('Xr root a b Branches wa={wideA} wb={widthB} kC={capK} kE={eslK} kR=1.3','''Xstart root split Strip dist=2.35 wid=3.15 rmult=1.3
XfanA split af Strip dist=0.95 wid=1.05 rmult=1.3
XfanB split bf Strip dist=3.90 wid=1.05 rmult=1.3
Xalong af a Strip dist=39 wid=6 rmult=1.3
Xblong bf b Strip dist=39 wid=2 rmult=1.3
XcerA a LocalCap cmul={capK} emul={eslK}
XcerB b LocalCap cmul={capK} emul={eslK}''')
 if case=='LongMount':
  rail=rail.replace('Lpad=0.8n','Lpad=1.4n').replace('Lextra=1n','Lextra=1.8n')
 s=s.replace('echo CASE','meas tran blo min v(b) from=1u to=80u\n          meas tran bhi max v(b) from=1u to=80u\n          echo CASE').replace('$&excursion','$&excursion $&vpre $&blo $&bhi')
 (dest/(case+'.inc')).write_text(rail)
 (dest/(case+'.cir')).write_text(s.replace('.include rail.inc','.include '+case+'.inc'))
 subprocess.run([sys.argv[1],'-n','-b','-o',case+'.log',case+'.cir'],cwd=dest,check=True,stdout=subprocess.DEVNULL)
 rows=[]
 for line in (dest/(case+'.log')).read_text().splitlines():
  if not line.startswith('CASE '):continue
  c=dict(zip('src ceramic esl bulk_uF ESR_mohm peak_Hz Zba_mohm A_min_V A_max_V B_exc_mV Bpre_V Bmin_V Bmax_V'.split(),map(float,line.split()[1:]),strict=True))
  rows.append(dict(**c,AB_pass=c['A_min_V']>=1.14 and c['A_max_V']<=1.26 and c['B_exc_mV']<=25,AC_above=c['Zba_mohm']>12.5))
 assert len(rows)==32
 csvout(dest/(case+'.csv'),rows)
 print(case,sum(r['AB_pass'] for r in rows),sum(r['AC_above'] for r in rows),max(rows,key=lambda r:r['B_exc_mV']),flush=True)
 for k in ['A_min_V','A_max_V','Bmin_V','Bmax_V']:print(k,min(r[k] for r in rows),max(r[k] for r in rows))
