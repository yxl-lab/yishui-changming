"""Music rides around each recorded performance, separately from the optional M&E."""
from pathlib import Path
import os,sys,subprocess,re,csv,json
import numpy as np
os.chdir(Path(__file__).resolve().parent.parent)
Path('qa').mkdir(exist_ok=True)
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import fftconvolve
sr=48000; N=120*sr
def read(name):
    fs,x=wavfile.read(name)
    assert fs==sr and len(x)==N
    return x if x.dtype=='float32' else x.astype('f')/32768
def meter(x):
    p=subprocess.run([os.environ.get('FF','ffmpeg'),'-nostdin','-hide_banner','-nostats','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=x.astype('<f4',copy=False).tobytes(),stderr=subprocess.PIPE,check=True)
    found=re.findall(r"^ *(I:|LRA:|Peak:) +([-0-9.]+)",p.stderr.decode().split('Summary:')[-1],re.M)
    return {key:float(v) for key,(_,v) in zip(['LUFS','LRA','dBTP'],found)}
def gain(db):return 10**(db*.05)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
entries=list(csv.DictReader(open('voice/timeline.tsv'),delimiter='\t'));assert len(entries)==11
x=read('voice/DX.wav')
bus=read('sound/ME.wav')
assert bus.shape==(N,2) and x.shape==(N,)
ride=np.zeros(12000)
clock=np.arange(12000)/100.
for cue in entries:
    let=cue['cue'];a=float(cue['in_s']);b=float(cue['out_s'])
    strength=dict(A=4.7,B=4.8,C=5.4,D=5.4,E=6.6,F=6.6,G=5.6,H=5.1,I=5.6,J=.35,K=4.85)[let]
    amp=smooth((clock-a+.74)/.64)*smooth((b+1.18-clock)/1.12)
    ride=np.maximum(ride,amp*strength)
for sec in range(120):
    idx=slice(sec*sr,(sec+1)*sr)
    bus[idx]*=gain(-np.interp(sec+np.arange(sr)/sr,clock,ride))[:,None]
x*=gain(.25)
for k in range(2):
    bus[:,k]+=x
    # A very short, low listening-room response on the VO only.
    ir=np.random.default_rng(716+k).normal(size=int(.23*sr)).astype('f')
    ir*=np.exp(-np.arange(len(ir))/(.043*sr));ir[:648]=0;ir*=.021/np.linalg.norm(ir)
    ir[865+k*77]+=.017
    for at in range(0,N,4*sr):
        if not np.any(x[at:at+4*sr]):continue
        rv=fftconvolve(x[at:at+4*sr],ir)
        end=min(at+len(rv),N)
        bus[at:end,k]+=rv[:end-at]
m=meter(bus);print('Pre',m)
bus*=gain(-16.6-m['LUFS'])
# Lookahead linked across the stereo pair, bypassed except on individual peaks.
p=maximum_filter1d(np.max(abs(bus),axis=1),size=2689)
level=uniform_filter1d(np.minimum(1.,gain(-2.1)/np.maximum(p,1e-6)),size=1281)
bus*=level[:,None]
out=meter(bus)
if out['dBTP']>-1.1:bus*=gain(-1.2-out['dBTP']);out=meter(bus)
print('Final',out,'Min. gain',20*np.log10(level.min()))
wavfile.write('voice/MIX.wav',sr,np.rint(bus*32767).astype('<i2'))
Path('qa/audio.json').write_text(json.dumps(out,indent=2))
