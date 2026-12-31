"""Check measured voltage extrema against native adaptive samples. Save event neighborhoods and time bins."""
import numpy as np, re, csv, sys
from pathlib import Path
origin=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
def meas(tag):
 log=(origin/(tag+'.log')).read_text(errors='replace')
 assert 'Total elapsed time:' in log and 'measurement failed' not in log.lower()
 return {k:float(v) for k,v in re.findall(r'^(\w+): [^\r\n=]*=([-+.eE0-9]+)',log,re.M)}
def raw(tag):
 f=origin/(tag+'.raw')
 marker='Binary:\n'.encode('utf-16le')
 with f.open('rb') as x:content=x.read(8192)
 j=content.index(marker)
 header=content[:j].decode('utf-16le')
 cols=re.findall(r'^\t\d+\t(\S+)\t',header,re.M)
 vals=np.memmap(f,dtype=[('t','<d'),('z','<f',(len(cols)-1,))],mode='r',offset=j+len(marker))
 assert len(vals)==int(re.search(r'Points:\s+(\d+)',header)[1])
 return vals['t'],vals['z'][:,cols.index('V(in)')-1]
cases=sys.argv[3:] or ['R5','Phase','Line','Fine','Common','Quarter']
results=[]
for case in cases:
 a=meas(case)
 assert abs(a['bmv']-max(a['bpre']-a['blo'],a['bhi']-a['bpre'])*1e3)<1e-5
 r={'test':case,**a}
 if case in ['Line','Fine','Quarter','Common']:
  t,v=raw(case)
  assert np.all(np.diff(t)>=0)
  bins=np.searchsorted(t,np.linspace(.001,.00108,81))
  lo,hi=bins[0],bins[-1]
  peak=lo+v[lo:hi].argmax()
  assert abs(v[lo:hi].min()-a['vinlo'])<1e-4 and abs(v[peak]-a['vinhi'])<1e-4
  r['peak_us_from_edge']=(t[peak]-.001)*1e6
  r['percent_reduction_above12_vs_R4_1ns']=100*(1-(a['vinhi']-12)/(16.7516345978-12))
  ix=slice(*np.searchsorted(t,[t[peak]-60e-9,t[peak]+100e-9]))
  np.savetxt(out/(case+'-peak.csv'),np.c_[(t[ix]-t[peak])*1e9,v[ix]],delimiter=',',fmt='%.10g',header='ns_from_peak,Vin_V',comments='')
  values=[(i,v[s:e].min(),v[s:e].max()) for i,(s,e) in enumerate(zip(bins,bins[1:]))]
  np.savetxt(out/(case+'-extrema.csv'),values,delimiter=',',fmt='%.10g',header='us_from_edge,minimum_V,maximum_V',comments='')
  del t,v
 results.append(r)
 print(case,*[round(a.get(k,0),6) for k in ['alo','ahi','bmv','vinlo','vinhi','start_vin','hf_rms','d1peak']],flush=True)
with (out/'Switching.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in results for k in row)))
 w.writeheader();w.writerows(results)
