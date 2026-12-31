from design import *
import numpy as np, re
dest=Path(sys.argv[2]) if len(sys.argv)>2 else BASE/'Simulation/Converter'
for tag in ['R5','Phase','standalone']:
 b=(Path(sys.argv[1])/(tag+'.raw')).read_bytes()
 magic='Binary:\n'.encode('utf-16le');j=b.index(magic);header=b[:j].decode('utf-16le')
 channels=re.findall(r'^\t\d+\t(\S+)\t',header,re.M)
 dtype=np.dtype(['<d'] if False else [('time','<d'),('signals','<f',(len(channels)-1,))])
 q=np.frombuffer(b[j+len(magic):],dtype=dtype);t=q['time'];z=q['signals']
 assert len(t)==int(re.search(r'Points:\s+(\d+)',header)[1]) and t[-1]>.00074
 print(tag,channels,len(t),t[-1])
 idx=np.arange(0,len(t),40)
 def save(suffix,idx):
  np.savetxt(dest/(tag+suffix+'.csv'),np.column_stack([t[idx]*1e6,z[idx,:-1]]),header='time_us,'+','.join(channels[1:-1]),comments='',delimiter=',',fmt='%.9g')
 save('-overview',idx)
 if tag!='standalone':
  edge=.001 if tag=='R5' else .0010005
  idx=np.flatnonzero(t>=edge-2e-6);save('-burst',idx[::2])
  print('peak current at burst',z[t>=edge,channels.index('I(L1)')-1].max())
  for n in ['V(va)','V(vb)','V(vout)']:
   v=z[:,channels.index(n)-1]
   print(n, 'startup max',v[t<edge].max(),'last 20us',v[t>edge+60e-6].min(),v[t>edge+60e-6].max())
 else:save('-ripple',np.flatnonzero(t>.0007))
