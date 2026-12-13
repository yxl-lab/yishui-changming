"""Conform dry narration and one-line Mandarin captions at 24 fps."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfiltfilt, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from score import CUES

SR=48000
FPS=24


def lufs(x):
    """K-weighted mono gated loudness at 48 kHz."""
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],
              [1.,-1.69065929318241,.73248077421585],x)
    y=lfilter([1.,-2.,1.],[1.,-1.99004745483398,.99007225036621],y)
    e=np.array([np.mean(y[i:i+19200]**2) for i in range(0,len(y)-19199,4800)])
    e=e[e>1.17e-7]
    return -.691+10*np.log10(e[e>.1*e.mean()].mean())


def stamp(frame):
    s,ms=divmod(round(frame*1000/FPS),1000)
    m,s=divmod(s,60)
    return f'00:{m:02d}:{s:02d},{ms:03d}'


def segment(raw,rate,at,to):
    y=raw[round(at*rate):round(to*rate)].astype('float64')
    assert len(y)>.10*rate
    n1,n2=round(rate*.004),round(rate*.012)
    y[:n1]*=np.sin(np.linspace(0,np.pi/2,n1))**2
    y[-n2:]*=np.cos(np.linspace(0,np.pi/2,n2))**2
    return y


def process(key,edit):
    rate,raw=wavfile.read(HERE/'takes'/f'{key}.wav')
    assert raw.ndim==1 and rate==24000 and np.all(np.isfinite(raw))
    parts=edit.get('segments',[[0,len(raw)/rate]])
    y=np.concatenate([segment(raw,rate,a,b) if a is not None else np.zeros(round(rate*b))
                      for a,b in parts])
    x=resample_poly(y,SR,rate)
    x=sosfiltfilt(butter(2,62,fs=SR,btype='highpass',output='sos'),x)
    if 'levels' in edit:
        x*=10**(np.interp(np.arange(len(x))/SR,*zip(*edit['levels']))/20)
    x*=10**((edit.get('level',-20.)-lufs(x))/20)
    # Gentle dynamic attenuation only on strong sibilants and peaks.
    s=sosfiltfilt(butter(2,5400,fs=SR,btype='highpass',output='sos'),x)
    env=np.sqrt(np.maximum(0.,uniform_filter1d(s*s,1057)))
    x-=s*np.clip((env-.014)*6.,0,.26)
    peak=maximum_filter1d(np.abs(x),size=1841)
    x*=uniform_filter1d(np.minimum(1.,.65/np.maximum(peak,1e-6)),size=921)
    return x


def edit_film():
    edits=json.loads((HERE/'selection.json').read_text())
    track=np.zeros(120*SR)
    timeline=['cue\tin_s\tout_s\tLUFS\tpeak_dBFS\ttext']
    subs=[]
    prev=0
    for key,(earliest,latest,caption,notes) in CUES.items():
        take=edits[key]
        x=process(key,take)
        n=len(x)/SR
        frame=round(FPS*take.get('at',(earliest+latest-n)/2))
        start=frame/FPS
        end=start+n
        assert earliest<=start<end<=latest,(key,start,end)
        line=f'{key}\t{start:.3f}\t{end:.3f}\t{lufs(x):.2f}\t{20*np.log10(np.max(abs(x))):.2f}\t{caption.replace("|","")}'
        print(line)
        timeline.append(line)
        j=round(start*SR)
        track[j:j+len(x)]=x
        pieces=[s.rstrip('，。') for s in caption.split('|')]
        edges=[frame-2]+[frame+round(t*FPS) for t in take.get('breaks',[])]+[round(end*FPS)+6]
        for a,b,txt in zip(edges[:-1],edges[1:],pieces,strict=True):
            assert prev<=a<b and b-a>=FPS and len(txt)<=16,(key,a,b,txt)
            subs.append(f'{len(subs)+1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n')
            prev=b
    assert prev<120*FPS and len(track)==5760000
    wavfile.write(HERE/'DX.wav',SR,np.rint(track*32767).astype('<i2'))
    (HERE/'zh.srt').write_text('\n'.join(subs),encoding='utf-8')
    (HERE/'timeline.tsv').write_text('\n'.join(timeline)+'\n',encoding='utf-8')
    print('LUFS',round(lufs(track),2),'peak dBFS', round(20*np.log10(np.max(abs(track))),2))


if __name__=='__main__':
    edit_film()
