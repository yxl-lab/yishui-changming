"""一水长明 | Render-ready Chinese ASS, 3840×2160, BT.709.

python3 captions.py [--fps 24] [--check /path/to/ffmpeg]
The converter uses the standard library. --check additionally asks libass to
rasterize every cue and checks for missing glyphs and clipped edges.
"""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
import re
import os
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SRT = HERE.parent / 'voice/zh.srt'
ASS = HERE / 'zh.ass'
HEADER = """[Script Info]
Title: 一水长明  /  普通话旁白
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,Songti SC,100,&H00EAF7FF,&H00EAF7FF,&H2E13100E,&H7215120C,-1,0,0,0,100,100,2.7,0,1,4,3,2,180,180,135,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


FONT = os.environ.get('YMY_CAPTION_FONT', 'Songti SC')
if any(c in FONT for c in ',\r\n') or not FONT.strip():
    raise ValueError('Expected a font family name')
HEADER=HEADER.replace('Style: Main,Songti SC,', 'Style: Main,' + FONT + ',')


def ms(text):
    h,m,s,t = re.fullmatch(r'(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})', text).groups()
    return ((int(h)*60 + int(m))*60 + int(s))*1000 + int(t)


def centis(t, fps):
    # Put each edit halfway between the last hidden frame and the first
    # visible frame. This also keeps adjacent, contiguous cues gapless.
    n,d=fps.numerator,fps.denominator
    frame=(t*n+1000*d-1)//(1000*d)
    ct=max(0, ((2*frame-1)*100*d+n)//(2*n))
    if (ct*n+100*d-1)//(100*d) != frame:
        raise ValueError('帧率超出 ASS 时码精度')
    return ct


def clock(ct):
    return f"{ct//360000}:{ct//6000%60:02}:{ct//100%60:02}.{ct%100:02}"


def wrap(text):
    if len(text)<=30:
        return text
    # Prefer the pause nearest the middle. Avoid stranded punctuation.
    valid=[i for i in range(max(1,len(text)-30),min(31,len(text)))
           if text[i] not in '。，？！、；：”）》' and text[i-1] not in '“（《']
    if not valid:
        raise ValueError('请把这条长句拆为两个时间段：'+text)
    k=min(valid,key=lambda i:abs(2*i-len(text))-(10 if text[i-1] in '。，？！、；：' else 0))
    return text[:k]+r'\N'+text[k:]


def cues(srt, fps):
    result=[]
    last=0
    content=srt.read_text(encoding='utf-8-sig').strip()
    for block in re.split(r'\n\s*\n',content):
        i,timing,*body=block.splitlines()
        a,b=map(ms,re.split(r'\s*-->\s*',timing.strip()))
        words=''.join(c.strip() for c in body)
        if not words or any(c in words for c in '{}\\'):
            raise ValueError(f'字幕 {i} 需要纯文本')
        start,end=centis(a,fps),centis(b,fps)
        if a<last or start>=end:
            raise ValueError(f'字幕 {i} 的时码重叠或时长不足一帧')
        result.append((start,end,wrap(words)))
        last=b
    return result


def compose(rows):
    return HEADER+''.join('Dialogue: 0,'+clock(a)+','+clock(b)
                          +r',Main,,0,0,0,,{\blur1.1\xshad0\yshad4}'+text+'\n'
                          for a,b,text in rows)


def check(rows,ffmpeg):
    temp = [(i*100,(i+1)*100,t) for i,(_,_,t) in enumerate(rows)]
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        Path(folder,'proof.ass').write_text(compose(temp),encoding='utf-8')
        cmd=[shutil.which(ffmpeg) or str(Path(ffmpeg).resolve()),'-hide_banner','-nostats','-f','lavfi',
             '-i',f'color=0x102b33:size=3840x2160:rate=1:duration={len(rows)}',
             '-vf','ass=proof.ass,crop=3840:500:0:1660,scale=960:125:flags=area',
             '-threads','1','-pix_fmt','gray','-f','rawvideo','pipe:1']
        proc = subprocess.run(cmd,cwd=folder,capture_output=True)
    log=proc.stderr.decode('utf-8','replace')
    if proc.returncode or 'failed to find any fallback' in log.lower() or 'failed to find font' in log.lower():
        raise RuntimeError(log)
    expected=960*125
    if len(proc.stdout)!=len(rows)*expected:
        raise RuntimeError('字幕试排帧数不符')
    for i in range(len(rows)):
        frame=proc.stdout[i*expected:(i+1)*expected]
        if max(frame)<180 or max(frame[0::960])>90 or max(frame[959::960])>90:
            raise RuntimeError(f'字幕 {i+1} 未正确显示或超出画面')
    print('libass 已试排',len(rows),'句，指定字体',FONT)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--fps',type=Fraction,default=Fraction(24))
    parser.add_argument('--check',metavar='FFMPEG')
    args=parser.parse_args()
    if args.fps<=0:
        parser.error('fps 必须为正数')
    rows=cues(SRT,args.fps)
    if args.check:
        check(rows,args.check)
    ASS.write_text(compose(rows),encoding='utf-8')
    print(f'{ASS.name} | {len(rows)} 句 | {args.fps} fps | {clock(rows[0][0])} – {clock(rows[-1][1])}')
