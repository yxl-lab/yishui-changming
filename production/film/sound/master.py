"""本文件只生成不含旁白的声轨，不对人声做预先闪避。"""
from engine import *
import subprocess,re,json
FF=os.environ.get('FF','ffmpeg')
def meter(path):
    report=subprocess.run([FF,'-hide_banner','-nostdin','-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True,text=True).stderr
    data=re.findall(r'^ *(I:|LRA:|Peak:) +([-0-9.]+)',report.split('Summary:')[-1],re.M)
    return {k:float(v) for k,(_,v) in zip(['LUFS','LRA','dBTP'],data)}
trim={
    '01_Silk':(0,.1,8,-.5,15,0,24,.5,32,.3,43,0,45,1,56,.7,76,.1,86,.1,95,0,108,0,116,-.2),
    '02_Breath':(0,.5,16,.2,21,1,38,.4,45,1.2,49,.3,55,.8,58,-.6,65,0,69,.3,75,0,87,.5,94,0,116,.5),
    '03_Strings':(0,-3,8,-3.5,17,-4,25,-3.5,32,-3.6,43,-2.6,46,-2,49,-3.9,54,-3,56,-1.8,
            58,-3,62,-3.8,66,-2.5,73,-3.6,79,-4.6,85,-3,87,-2.4,90,-3,96,-3.2,99,-5,107,-4,112,-3.9,117,-3),
    '04_Water':(0,.2,5,-1,13,-1,18,-1.6,26,.2,31,.2,35,-.2,44,-1.1,56,-1.2,65,-2,69,0,74,-1,76,-.8,79,-3.6,83,-3.8,85,-1.2,87,.1,
            99,-.7,105,0,107,-.2,114,-.2,118,-2)}
def master():
    y=np.zeros((N,2),'f')
    for name,points in trim.items():
        r,x=wav.read(name+'.wav')
        assert r==R and x.shape==y.shape
        auto(x,points)
        if name=="01_Silk":x*=amp(.9)
        y+=x
    del x
    path=Path('ME.wav')
    temp=Path('.master.wav')
    wav.write(temp,R,y)
    stats=meter(temp)
    amount=-23.-stats['LUFS']
    y*=amp(amount)
    print('Master gain',amount,flush=True)
    assert np.isfinite(y).all() and np.max(abs(y))<.89
    assert not y[0].any() and not y[-1].any()
    wav.write(temp,R,y)
    stats=meter(temp)
    assert abs(stats['LUFS']+23)<.2 and stats['dBTP']<=-1.5
    stats.update({'samples':N,'rate':R,'channels':2,'gain_dB':amount,'additional_gain_dB':{'01_Silk':0.9},'L/R':round(float(np.corrcoef(y.T)[0,1]),4),
                  'stems_dB_seconds':trim,'second_rms_dBFS':np.round(db(np.sqrt((y**2).reshape(120,-1).mean(axis=1))).astype(float),1).tolist()})
    print(stats)
    Path('master.json').write_text(json.dumps(stats,indent=1)+'\n')
    temp.replace(path)
if __name__=='__main__':master()
