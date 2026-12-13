"""Container validation and frame-by-frame track timing."""
from pathlib import Path
import os,subprocess,struct,sys
def u(p):return int.from_bytes(p,'big')
def children(blob):
    off=0
    while off<len(blob):
        length=u(blob[off:off+4]);tag=blob[off+4:off+8]
        assert length>=8 and off+length<=len(blob)
        yield tag,blob[off+8:off+length],off+8
        off+=length
def get(b,tag):return next((data,off) for key,data,off in children(b) if key==tag)
def inspect(path,subtitle_off=False):
    with path.open('r+b' if subtitle_off else 'rb') as f:
        while True:
            header=f.read(8)
            assert len(header)==8
            if header[4:8]==b'moov':break
            assert u(header[:4])>=8
            f.seek(u(header[:4])-8,1)
        base=f.tell()
        movie=f.read(u(header[:4])-8)
        h,_=get(movie,b'mvhd')
        dur=u(h[16:20])/u(h[12:16]);assert dur==120
        tracks=[]
        for tag,track,offset in children(movie):
            if tag!=b'trak':continue
            head,idx=get(track,b'tkhd')
            mdia,_=get(track,b'mdia')
            kind=get(mdia,b'hdlr')[0][8:12]
            enabled=bool(head[3]&1)
            duration=u(head[20:24])/u(h[12:16])
            if kind in [b'sbtl',b'subt',b'text'] and enabled and subtitle_off:
                f.seek(base+offset+idx+3); f.write(bytes([head[3]&254]));enabled=False
            stbl=get(get(mdia,b'minf')[0],b'stbl')[0]
            count=u(get(stbl,b'stsz')[0][8:12])
            if kind==b'vide':
                assert count==2880 and duration==120 and enabled
                ts=get(stbl,b'stts')[0]
                assert u(ts[4:8])==1 and u(ts[8:12])==2880 and u(ts[12:16])==1000
            if kind==b'soun':
                assert duration==120 and enabled==(len(tracks)==1)
            tracks.append((kind.decode(),duration,enabled,count))
        assert len(tracks)==(4 if '可选字幕' in path.stem else 2 if '1080' in path.stem else 3)
        print(path,tracks)
if __name__=='__main__':
    for name in Path('deliverables').glob('*.mp4'):
        inspect(name,'--disable-subtitles' in sys.argv and '可选字幕' in name.stem)
