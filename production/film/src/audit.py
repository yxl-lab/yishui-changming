"""Run after final encoding. Check every frame and the decoded audio against the mix."""
from pathlib import Path
from check import inspect
import os,numpy as np, subprocess, sys, json, csv, wave
from story import shots
root=Path('deliverables')
Path('qa/final').mkdir(exist_ok=True,parents=True)
ff=[os.environ.get('FF','ffmpeg'),'-v','error','-nostdin','-y','-xerror']
name=sys.argv[1];movie=root/('一水长明'+dict(main='',alt='·可选字幕',mobile='·1080p')[name]+'.mp4')
inspect(movie)
cuts=[int(s[0]*24) for s in shots[1:]]
def decoded(cmd):
    return subprocess.run(cmd,check=True,stdout=subprocess.PIPE).stdout
def read_track(path,num):
    return np.frombuffer(decoded(ff+['-i',str(path),'-map','0:a:'+str(num),'-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
def compare(y,x):
    assert y.shape[0]>=5760000 and y.shape[0]<5762048
    y=y[:5760000];x=x[:5760000]
    corr=(x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())
    return float(corr)
ref=read_track('voice/MIX.wav',0);a=read_track(movie,0)
co=compare(a,ref)
print('mix sync',co,flush=True);assert co>.995
del ref,a
if name!='mobile':
    me=compare(read_track(movie,1),read_track('sound/ME.wav',0))
    print('music & effects sync',me,flush=True);assert me>.995
if name=='alt':
    subs=decoded(ff+['-i',str(movie),'-map','0:s','-c:s','srt','-f','srt','-']).decode()
    assert subs.strip()==Path('voice/zh.srt').read_text().strip()
    Path('qa/extracted.srt').write_text(subs)
    print('19 matching captions',flush=True)
if name=='mobile':
    blob=decoded(ff+['-threads','3','-i',str(movie),'-filter_threads','2','-vf','scale=128:72,format=gray','-f','rawvideo','-'])
    frames=np.frombuffer(blob,'u1').reshape(-1,72,128).astype('f')
    assert len(frames)==2880
    avg=frames.mean(axis=(1,2));change=np.abs(np.diff(frames,axis=0)).mean(axis=(1,2))
    black=[int(i) for i in np.where(avg<10)[0] if i>24 and i<2856 and abs(i-2352)>24]
    still=[int(i) for i in np.where(change==0)[0] if i>24 and i<2856 and abs(i-2352)>24]
    jumps=[int(i) for i in np.where(change>13)[0] if i+1 not in cuts]
    print('unexpected dark frames',black,'repeat',still,'jumps',jumps,'opening min',avg[195:407].min())
    assert not black and not still and not jumps and avg[195:407].min()>95
    times=[67,270,324,467,682,882,969,1146,1196,1247,1429,1521,1640,1710,1879,1942,1995,2068,2178,2240,2289,2410,2481,2559,2690,2730,2820]
    subprocess.run(ff+['-threads','3','-i',str(movie),'-filter_threads','2','-vf',"select='"+'+'.join(f'eq(n,{t})' for t in times)+"',scale=640:360",'-fps_mode','passthrough','-threads','1','-q:v','2','qa/final/%03d.jpg'],check=True)
    subprocess.run(ff+['-i','qa/final/%03d.jpg','-vf','scale=416:-2,tile=3x5:padding=3','-q:v','2','qa/final/sheet%02d.jpg'],check=True)
if name=='alt':
    subprocess.run(ff+['-threads','3','-i',str(movie),'-map','0:v','-f','null','-'],check=True)
print('OK',movie,flush=True)
