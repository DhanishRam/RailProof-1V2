"""Finite-volume DC comparison of the positive conductor, from R5 Altium pad and route readbacks."""
from pathlib import Path
import sys,csv,os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from shapely import box,LineString,union_all,contains_xy,get_parts
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import label
base=Path(__file__).resolve().parents[1]
d=base/'Design/R5'
out=Path(sys.argv[1]) if len(sys.argv)>1 else base/'Simulation/R5'
out.mkdir(exist_ok=True,parents=True)
def rows(f):
 return list(csv.DictReader((d/f).open(encoding='utf-8-sig')))
p={}
for a in rows('pad-readback.csv'):
 ref,pin,n,x,y,w,h=a.values()
 if n!='1V2_ROOT':continue
 x,y,w,h=map(float,[x,y,w,h])
 p[ref]=box(x-w/2,y-h/2,x+w/2,y+h/2)
copper=list(p.values())
for row in rows('route-readback.csv'):
 n,layer,x,y,u,v,w=row.values()
 if layer!='1' or n!='1V2_ROOT':continue
 x,y,u,v=map(float,[x,y,u,v])
 shape=box(x,y,u,v) if w=='fill' else LineString([(x,y),(u,v)]).buffer(float(w)/2)
 if w=='fill' and shape.bounds==(27.5,15.6,30.,20.1):wide=shape
 else:copper.append(shape)
def solve(kind,h,extra):
 sheet=max(get_parts(union_all(copper+extra)),key=lambda a:a.area)
 xx=np.arange(13+h/2,74,h)
 yy=np.arange(11+h/2,29,h)
 ok=contains_xy(sheet,xx[None,:],yy[:,None])
 # Thin open-ended sense stubs can break into isolated pixels at coarse resolution.
 labels,nconn=label(ok)
 ok=labels==(np.bincount(labels.ravel())[1:].argmax()+1)
 y,x=np.where(ok)
 ix=np.full(ok.shape,-1,dtype=int)
 N=len(x)
 ix[y,x]=np.arange(N)
 ax=np.concatenate([ix[:-1].ravel(),ix[:,:-1].ravel()])
 bx=np.concatenate([ix[1:].ravel(),ix[:,1:].ravel()])
 mask=(ax>=0)&(bx>=0)
 a=ax[mask];b=bx[mask]
 m=np.ones(len(a))
 G=coo_matrix((np.r_[m,m,-m,-m],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(N,N)).tocsc()
 def pad(k):
  sel=contains_xy(p[k],xx[x],yy[y])
  assert sel.any(),k
  return sel/sel.sum()
 I=2.5*pad('L1')-2.25*pad('J2')-.25*pad('J3')
 assert abs(sum(I))<1e-9
 U=np.r_[0,spsolve(G[1:,1:],I[1:])]
 residual=np.max(abs(G@U-I))
 assert residual<1e-7
 # 35 um copper sheet in mOhm/square. A 25% return allowance and 30% stress are separate factors.
 U*=17.24/35
 at=lambda k:(U*pad(k)).sum()
 bank=(at('C10')+at('C11'))/2
 drop=bank-at('J2')
 note=dict(copper=kind,grid_mm=h,cells=N,max_KCL_A=residual,A_L1_mV=drop,B_L1_mV=bank-at('J3'),A_125_mV=1.25*drop,A_stress_mV=1.25*1.3*drop,C10_A_stress_mV=1.625*(at('C10')-at('J2')),C11_A_stress_mV=1.625*(at('C11')-at('J2')),TP1_TP2_positive_mV=1.625*(at('TP1')-at('TP2')))
 print(note,flush=True)
 if kind=='R5' and h==.1:
  Z=np.full(ix.shape,np.nan)
  Z[y,x]=1.625*(bank-U)
  np.savetxt(out/'Sheet-map-mV.csv',Z,delimiter=',',fmt='%.5f')
 return note
data=[solve(tag,h,m) for h in [.20,.1,.05] for tag,m in [('WithoutExtraFill',[]),('R5',[wide])]]
with (out/'Sheet.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
