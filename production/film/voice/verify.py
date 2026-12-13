"""Check timing, edits, dry-track levels and caption order using Python 3.9+."""
import csv
import hashlib
import json
import re
import wave
from array import array
from pathlib import Path
from score import CUES

DIR=Path(__file__).resolve().parent
with wave.open(str(DIR/'DX.wav'),'rb') as track:
    assert track.getparams()[:4]==(1,2,48000,5760000)
    data=track.readframes(track.getnframes())
table=list(csv.DictReader((DIR/'timeline.tsv').open(),delimiter='\t'))
assert len(table)==len(CUES)
selected=json.loads((DIR/'selection.json').read_text())
last=0
for row,key in zip(table,CUES):
    cue=CUES[key]
    assert row['cue']==key and row['text']==cue[2].replace('|','')
    take=DIR/'takes'/(key+'.wav')
    source=DIR/selected[key]['source']
    assert source==take and take.stat().st_size>24000,key
    assert hashlib.sha256(take.read_bytes()).hexdigest()==selected[key]['sha256'],key
    start,end=float(row['in_s']),float(row['out_s'])
    assert cue[0]<=start<end<=cue[1]
    a,b=round(cue[0]*96000),round(cue[1]*96000)
    assert data[last:a]==bytes(a-last)
    samples=array('h',data[a:b])
    peak=max(map(abs,samples))
    assert 3000<peak<31000 and -23<float(row['LUFS'])<-18
    last=b
assert data[last:]==bytes(len(data)-last)


def frame(s):
    fields=re.match(r'^(\d\d):(\d\d):(\d\d),(\d\d\d)$',s)
    h,m,t,ms=map(int,fields.groups())
    f=(3600*h+m*60+t+ms/1000)*24
    assert abs(f-round(f))<.013
    return round(f)


captions=(DIR/'zh.srt').read_text().strip().split('\n\n')
pieces=[(key,p.rstrip('，。')) for key in CUES for p in CUES[key][2].split('|')]
assert len(captions)==len(pieces)
last=0
for index,(line,(key,expected)) in enumerate(zip(captions,pieces),1):
    i,ts,txt=line.splitlines()
    a,b=map(frame,ts.split(' --> '))
    assert int(i)==index and txt==expected and len(txt)<=16
    assert last<=a<=b-24 and b<=120*24
    assert CUES[key][0]-.15<=a/24 and b/24<=CUES[key][1]+.30
    last=b
print('Checked 120 s, mono 48 kHz PCM16,',len(CUES),'voice cues,',len(captions),'one-line captions.')
