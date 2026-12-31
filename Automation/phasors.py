"""Validate every ngspice peak with a separate impedance calculation and extend to 10 MHz."""
from pathlib import Path
import sys,csv
import numpy as n
source=Path(sys.argv[1])
def parallel(a,b):return a*b/(a+b)
def strip(sq):return sq*(.01724*1.25*1.3/35+w*1.25663706e-9*.15)
def cap(c,r,l):return .001*r+w*l*e*1e-9+1/(w*c*1e-6)
results=[]
for kind in ['Strips','Access','LongMount','Independent']:
 table=list(csv.DictReader((source/(kind+'.csv')).open()))
 for i,row in enumerate(table):
  v=lambda k:float(row[k])
  e=v('esl');c=v('ceramic');p=v('source')
  scale=kind in ('LongMount','Independent')
  access=kind!='Strips'
  f=n.r_[5e4*10**(n.arange(201)/200),1e4*10**(n.arange(601)/200)]
  w=2j*n.pi*f
  root=parallel((.003+w*8e-9)*p,cap(66*c,2,.5))
  common=root+strip(2.35/4.5 if access else 0)
  af=strip(39/6+(.95/2.5 if access else 0))
  bf=strip(39/2+(3.90/1.05 if access else 0))
  pad=cap(7*c,4,1.4 if scale else .8)
  a,b=[parallel(pad,cap(v('C'+j+'_uF'),v('C'+j+'_mohm'),1.8 if scale else 1)) for j in ['15','14']]
  bus=parallel(common,bf+b)
  z=n.abs(a/(a+af+bus)*bus*b/(bf+b))*1000
  high=z[201:];broad=201+int(high.argmax())
  limited=z[:201];k=int(limited.argmax())
  diff=abs(limited[k]-v('Z_mohm'))
  assert diff<.001,(kind,i,diff,limited[k],v('Z_mohm'))
  results.append(dict(model=kind,row=i+1,ngspice_mohm=v('Z_mohm'),calc_mohm=limited[k],error_mohm=diff,peak_Hz=f[broad],broad_peak_mohm=z[broad],over_limit=z[broad]>12.5))
with (source/'Broadband.csv').open('w',newline='') as out:
 wr=csv.DictWriter(out,fieldnames=list(results[0]));wr.writeheader();wr.writerows(results)
print(len(results),'checks. Maximum difference in milliohms',max(i['error_mohm'] for i in results))
print('Broadband flags',sum(i['over_limit'] for i in results),max(results,key=lambda i:i['broad_peak_mohm']))
