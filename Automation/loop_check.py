"""R5 series voltage injection. Run on local LTspice raw data. Needs NumPy."""
from pathlib import Path
import sys, re, csv
import numpy as np

def write(file, rows):
    with file.open('w', newline='') as handle:
        writer=csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def read(file):
    b=file.read_bytes()
    mark='Binary:\n'.encode('utf-16le')
    ix=b.index(mark)
    header=b[:ix].decode('utf-16le')
    names=re.findall(r'^\t\d+\t(\S+)\t',header,re.M)
    assert 'FastAccess' not in header
    q=np.frombuffer(b[ix+len(mark):],dtype=[('t','<d'),('v','<f',(len(names)-1,))])
    assert len(q)==int(re.search(r'Points:\s+(\d+)',header)[1])
    offset=re.search(r'Offset:\s+([0-9.Ee+-]+)',header)
    time=np.abs(q['t'])+(float(offset[1]) if offset else 0.0)
    assert np.all(np.diff(time)>=0) and time[0]<0.001 and time[-1]>=0.00174999
    return time, {s.lower():q['v'][:,i] for i,s in enumerate(names[1:])}

def crossing(freq,db,phase):
    hits=[]
    for i in np.flatnonzero(np.diff(np.signbit(db))):
        a=db[i]/(db[i]-db[i+1])
        fc=freq[i]*(freq[i+1]/freq[i])**a
        pm=180+phase[i]+a*(phase[i+1]-phase[i])
        hits.append((round(fc,1),round(pm,2)))
    return hits

def check(folder,tag):
    raw=folder/(tag+'.raw')
    time,signals=read(raw)
    tones=re.findall(r'SINE\(0 (\S+) (\d+)k ',(folder/(tag+'.cir')).read_text())
    freq=np.array([int(f)*1000 for a,f in tones])
    amplitude=float(tones[0][0])
    assert len(freq)>3 and np.all(freq%4000==0)
    n=250000
    tgrid=.001+np.arange(3*n)*1e-9
    spectra={}
    stress=[]
    for name,s in signals.items():
        v=np.interp(tgrid,time,s)
        if name in ['v(drive)','v(vout)']:
            spectra[name]=np.fft.rfft(v.reshape((3,n)),axis=1)[:,freq//4000]*2/n
        stress.append(dict(name=name,mean=v.mean(),rms=np.sqrt(np.mean(v*v)),AC_rms=v.std(),minimum=v.min(),maximum=v.max()))
    write(folder/(tag+'-ranges.csv'),stress)
    a,b=spectra['v(vout)'],spectra['v(drive)']
    amp=np.abs((b-a).mean(axis=0))
    assert np.max(abs(amp/amplitude-1))<.01
    loop=-a.mean(axis=0)/b.mean(axis=0)
    gain=20*np.log10(abs(loop))
    phase=np.rad2deg(np.unwrap(np.angle(loop)))
    if phase[0]>0:phase-=360
    window_gains=20*np.log10(abs(a/b))
    window_angles=np.angle((-a/b)/loop,deg=True)
    values=[]
    for j,f in enumerate(freq):
        values.append(dict(freq_Hz=int(f),inj_mV=amp[j]*1000,root_mV=abs(a.mean(axis=0)[j])*1000,
                    sense_mV=abs(b.mean(axis=0)[j])*1000,loop_dB=gain[j],phase_deg=phase[j],
                    gain_span_dB=np.ptp(window_gains[:,j]),phase_span_deg=np.ptp(window_angles[:,j])))
    write(folder/(tag+'-loop.csv'),values)
    print(tag,'points',len(time),'signals',list(signals))
    print('0 dB interpolations (Hz, deg)',crossing(freq,gain,phase))
    print('0 dB per segment', [crossing(freq,gi,phase+pi) for gi,pi in zip(window_gains,window_angles)])
    for item in values:
        if abs(item['loop_dB'])<3 or item['freq_Hz'] in [4000,20000,40000,60000,80000,100000,148000,220000,300000,408000]:
            print(' '.join(str(round(v,3)) for v in item.values()))
if __name__=='__main__':
    for tag in sys.argv[2:] or ['Full','Half']:
        check(Path(sys.argv[1]),tag)
