"""Validate samples, frame counts, loudness and exact summation of the four buses."""
from engine import *
from master import meter
import json, hashlib
manifest=json.loads(Path('notes.json').read_text())
for key,meta in manifest.items():
    data=(Path('samples')/(key+'.wav')).read_bytes()
    assert len(data)==meta['bytes']
    assert hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()==meta['sha']
del data
stats=json.loads(Path('master.json').read_text())
check=np.zeros((N,2),'f')
for name,points in stats['stems_dB_seconds'].items():
    r,s=wav.read(name+'.wav')
    assert s.shape==(N,2) and r==R and s.dtype==np.float32
    auto(s,points)
    s*=amp(stats['additional_gain_dB'].get(name,0))
    check+=s
    del s
check*=amp(stats['gain_dB'])
r,y=wav.read('ME.wav')
assert np.array_equal(check,y) and r==R
assert abs(y).max()<.8 and not np.any(y[0]) and not np.any(y[-1])
m=meter('ME.wav')
assert -23.2 <=m['LUFS']<=-22.8 and m['dBTP']< -1.5
print(len(manifest),'samples checked, identical stem sum,',r,'Hz',y.shape,m)
print('SHA256',hashlib.sha256(Path('ME.wav').read_bytes()).hexdigest())
