"""一水长明 • 离线声音引擎，秒、分贝、MIDI 音高、等功率声像。"""
from functools import lru_cache
from pathlib import Path
import os, sys, warnings, math
from math import pi, tau
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
sys.dont_write_bytecode=True
import numpy as np
import scipy.signal as ss
from scipy.io import wavfile as wav
from scipy.ndimage import gaussian_filter1d
warnings.simplefilter("ignore",wav.WavFileWarning)
R=48000
N=120*R
def amp(db):return 10**(db*.05)
def db(x):return 20*np.log10(np.maximum(x,1.e-12))
def rms(x):return np.sqrt(np.mean(x**2))
def seconds(d):return np.arange(round(d*R),dtype='f')/R
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3.-2*x)
def fade(t,ai,release):
    return smooth(t/max(.0001,ai))*smooth((t[-1]-t)/max(.0001,release))
def filt(x,lo=0,hi=0,n=2):
    if not lo and not hi:return x
    mode='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    sections=ss.butter(n,[lo,hi] if lo and hi else lo or hi,btype=mode,fs=R,output='sos')
    return ss.sosfilt(sections,x,axis=0).astype('f')
def drift(rng,t,scale):
    x=np.arange(0,t[-1]+scale,scale)
    return np.interp(t,x,rng.normal(0,1,len(x))).astype('f')
def noise(rng,t,lo,hi,n=2):
    x=filt(rng.standard_normal(len(t),dtype='f'),lo,hi,n)
    return x/(rms(x)+1.e-12)
def osc(f):return np.sin(np.cumsum(np.asarray(f),dtype='d')*(tau/R)).astype('f')
def auto(x,points):
    # Keep long curves sample accurate while bounding peak memory.
    for k in range(0,len(x),R*5):
        a=x[k:k+R*5]
        t=(np.arange(len(a))+k)/R
        v=amp(np.interp(t,points[::2],points[1::2])).astype('f')
        a*=v[:,None] if x.ndim>1 else v

class Track:
    def __init__(self,name,seed):
        self.name=name
        self.rng=np.random.default_rng(seed)
        self.u=self.rng.uniform
        self.x=np.zeros((N,2),'f')
    def put(self,at,x,level,p=0,width=.54,ref=None):
        if ref is None:ref=rms(x)
        k=round(at*R)
        n=min(len(x),N-k)
        if n<=0:return
        y=self.x[k:k+n]
        s=x[:n]
        r=amp(level)/(ref+1.e-11)
        if s.ndim==1:
            l,m=s,s
        else:
            l,m=s[:,0],s[:,1]
            mid=.5*(l+m)
            l=mid+width*(l-mid)
            m=mid+width*(m-mid)
        y[:,0]+=l*(r*math.sqrt(1-p))
        y[:,1]+=m*(r*math.sqrt(1+p))
    def space(self,rt,delay,wet,cut,early=0.5):
        # Independent, gently decorrelated tails, diffuse highs decay first.
        for chan in range(2):
            t=seconds(rt*1.42)
            ir=np.zeros_like(t)
            for lo,hi,life,v in [(80,600,1,.52),(600,cut*.64,.84,.8),(cut*.64,cut,.56,.55)]:
                ir+=noise(self.rng,t,lo,hi)*v*np.exp(-6.91*t/rt/life)
            ir*=smooth(t/.045)
            ir/=np.sqrt(np.sum(ir**2))
            for dt,q in [(.002,.53),(.012,-.41),(.027,.33),(.041,.38),(.059,-.18),(.078,.19)]:
                ir[round(R*(dt+self.u(.001,.005)))]+=q*early
            start=round(R*delay)
            send=self.x[:,chan]+.22*self.x[:,1-chan]
            tail=ss.oaconvolve(send,ir)[:N-start]
            self.x[start:,chan]+=tail*(wet*rms(send)/(rms(tail)+1.e-8))
    def done(self,rt,delay,wet,cut,points=(),low=39):
        self.space(rt,delay,wet,cut)
        y=filt(self.x,low,0)
        if points:auto(y,points)
        y[:R]*=smooth(seconds(1)/.31)[:,None]
        y[-R*3:]*=smooth(seconds(3)[::-1]/2.42)[:,None]
        y[-2400:]=0.
        assert np.isfinite(y).all() and np.max(abs(y))<.98
        print(self.name,'Peak %.1f  RMS %.1f'%(db(np.max(abs(y))),db(rms(y))),flush=True)
        wav.write(self.name+'.wav',R,y)

# Keyboard assignments use sounding pitch. The raw harp labels use a different octave scale.
library={
 'cl':{'E1':40,'G1':43,'B1':47,'D2':50,'F2':53,'A2':57},
 'va':{'C2':48,'G2':55,'B2':59,'D3':62,'F3':65,'A3':69},
 'vn':{'A2':57,'D3':62,'A3':69,'C4':72,'E4':76},
 'hp':{'D2':37.94,'A2':44.95,'E3':51.95,'G3':54.92,'D4':61.88,'A4':68.91},
 'fl':{'C3':59.96,'E3':63.99,'A3':68.97,'C4':72.01},
 'fn':{'C3':59.96,'E3':63.98,'A3':69},
 'br':{'G2':55.02,'D3':62.01,'G3':67.02},
 'dt':{'B1':47.01,'Ds2':51,'Fs2':53.99,'Gs2':56.04,'Cs3':61.4,'Fs3':65.91,'B3':71.02},
 'dv':{'B1':47.58,'Ds2':51.56,'Gs2':56.63,'Ds3':63.8}}
@lru_cache(12)
def sample(name):
    r,x=wav.read('samples/'+name+'.wav')
    x=x.astype('f')/2**(x.dtype.itemsize*8-1)
    if x.ndim==1: x=np.column_stack((x,x))
    return r,x

class Instruments(Track):
    def play(self,inst,at,pitch,duration,level,pan,shape=0):
        keys=library[inst]
        leaf=min(keys,key=lambda k:abs(keys[k]-pitch))
        r,src=sample(inst+leaf)
        wind=inst in ('fl','fn','br')
        pluck=inst in ('dt','dv','hp')
        skip=0 if pluck else self.u(.045,.39) if wind else self.u(.12,.76)
        shift=pitch-keys[leaf]+self.u(-.027,.027)
        length=min(duration,((len(src)-1)/r-skip)*2**(-shift/12)-.06)
        t=seconds(length)
        bend=np.zeros(len(t),'f')
        if wind:
            # Place partial grace notes and a shallow pitch fall inside one breath.
            bend+=shape*(1-smooth(t/self.u(.086,.211)))
            bend-=self.u(.045,.18)*smooth((t-.81*length)/(.19*length))
            bend+=.021*drift(self.rng,t,.067)
            if inst=='fn':bend+=.063*np.sin(t*self.u(28,34))*smooth(t/.53)
        if pluck:
            bend+=shape*smooth((t-.089)/.17)*(1-smooth((t-.42)/.38))
        idx=np.cumsum(2**((shift+bend)*(1/12)),dtype='d')*(r/R)+skip*r
        ids=np.arange(len(src))
        x=np.column_stack([np.interp(idx,ids,c) for c in src.T]).astype('f')
        if pluck:
            x=filt(x,49 if inst!='hp' else 28, self.u(2880,4900) if inst!='hp' else 3960,3)
            x*=fade(t,.0006,min(.86,length*.29))[:,None]
            ref=max(rms(x[:int(.303*R)]),np.max(abs(x))*.12)
            width=.47
        elif wind:
            x=filt(x,145,6380,2)
            x*=fade(t,min(.23*length,self.u(.092,.206)),min(.32*length,.58))[:,None]
            x*=(1+.088*drift(self.rng,t,.19))[:,None]
            ref=rms(x)
            width=.57
        else:
            x=filt(x,44,3230 if inst=='cl' else 4760)
            attack=length*self.u(.18,.37)
            env=fade(t,attack,length*self.u(.25,.44))
            env*=.88+.18*np.sin(2*pi*t/length+self.u(-2,2))
            x*=env[:,None]
            ref=rms(x)
            width=.88
        self.put(at,x,level,pan,width,ref)
