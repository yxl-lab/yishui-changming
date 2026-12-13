"""Render the two isolated 3840x2160 straight-alpha title layers for 一水长明.

Requires Pillow, NumPy and the local typefaces. Set YMY_BRUSH and YMY_SONG
to locate MaShanZheng.ttf and the Apple Songti.ttc collection on other hosts.
Run with --proof for a reduced contact sheet on representative flat colors.
"""
from pathlib import Path
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BRUSH = Path(os.environ.get("YMY_BRUSH", HERE/"MaShanZheng.ttf"))
SONG = Path(os.environ.get("YMY_SONG", "/System/Library/Fonts/Supplemental/Songti.ttc"))
SIZE = (3840, 2160)
CX = SIZE[0]//2
AA = 3


def glyph(ch, font):
    # Bounds are taken from ink rather than the em square, especially for 一.
    pad = font.size
    ink = Image.new("L", (2*pad, 2*pad))
    ImageDraw.Draw(ink).text((pad,pad), ch, font=font, anchor="mm", fill=255)
    return ink.crop(ink.getbbox())


def line(words, size, tracking, index=6):
    index=int(os.environ.get('YMY_SONG_INDEX',index if SONG.suffix.lower()=='.ttc' else 0))
    font = ImageFont.truetype(SONG, size*AA, index=index)
    width = sum(font.getlength(c) for c in words) + (len(words)-1)*tracking*AA
    ink = Image.new("L", (round(width+size*AA), size*AA*2))
    pen = ImageDraw.Draw(ink)
    x = size*AA/2
    for char in words:
        pen.text((round(x), size*AA), char, anchor="lm", font=font, fill=255)
        x += font.getlength(char)+tracking*AA
    return ink.crop(ink.getbbox())


def brushwork():
    # The long leading stroke, raised sweep of 水, and smaller final 明
    # have different ink widths and baseline offsets.
    data = [
        ('一', -641,  0,  388,  61,  2),
        ('水', -220,  2,  326, 333, -1),
        ('长',  168, -9,  306, 299,  2),
        ('明',  517,  5,  261, 285, -1),
    ]
    font = ImageFont.truetype(BRUSH, AA*420)
    page = Image.new('L', (AA*1830, AA*426))
    for ch,x,y,w,h,angle in data:
        letter = glyph(ch, font).resize((w*AA, h*AA), Image.Resampling.LANCZOS)
        letter = letter.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        page.paste(letter, ((915+x)*AA-letter.width//2,(213+y)*AA-letter.height//2))
    return page


def gild(mask, high, low, seed):
    # Foil speckle follows the field of pigment, never opaque outside it.
    mask = mask.resize((round(mask.width/AA), round(mask.height/AA)),Image.Resampling.LANCZOS)
    rng = np.random.default_rng(seed)
    w,h = mask.size
    y,x = np.mgrid[0:h,0:w].astype(np.float32)
    def noise(dx,dy):
        grid = rng.standard_normal((round(h/dy)+1,round(w/dx)+1)).astype('f')
        return np.asarray(Image.fromarray(grid).resize((w,h), Image.Resampling.BICUBIC))
    fibers = noise(13,1.1)
    flecks = noise(1.3,1.3)
    washed = noise(82,47)
    tint = np.clip(0.06+.89*y/h+.055*np.sin(.011*x)+.07*washed,0,1)
    rgb = np.array(high) + np.outer(tint,np.subtract(low,high)).reshape(h,w,3)
    rgb += (fibers*4.5+flecks*6+washed*3.3)[:,:,None]
    alpha = np.asarray(mask) * np.clip(1.022+.039*flecks+.041*fibers, .65, 1.)
    return Image.fromarray(np.dstack((rgb,alpha)).clip(0,255).astype('uint8'))


def paste(page, layer, y, strength=.85):
    px,py = CX-layer.width//2, y-layer.height//2
    # Bake a broad, low-contrast penumbra for legibility over glints of water.
    margin=60
    shade = Image.new("RGBA", (layer.width+2*margin,layer.height+2*margin), (2,11,14,0))
    shape = Image.new('L',shade.size)
    shape.paste(layer.getchannel('A'), (margin,margin+4))
    shade.putalpha(shape.filter(ImageFilter.GaussianBlur(11)).point(lambda v:v*strength))
    page.alpha_composite(shade,(px-margin,py-margin))
    page.alpha_composite(layer,(px,py))


def rule(page,y):
    length = 144
    shape = Image.new('RGBA',(length,3))
    pen = ImageDraw.Draw(shape)
    for t in range(length):
        a = round(196*np.sin(np.pi*(t+.5)/length)**.5)
        pen.line((t,0,t,2),fill=(241,206,147,a))
    paste(page,shape,y)


def inscription(page,text,size,tracking,y):
    layer = line(text,size,tracking)
    layer = layer.resize((round(layer.width/AA),round(layer.height/AA)),Image.Resampling.LANCZOS)
    label = Image.new("RGBA",layer.size,(255,237,206,255))
    label.putalpha(layer)
    paste(page,label,y,1.05)


def draw(title):
    page = Image.new("RGBA", SIZE)
    if title:
        paste(page,gild(brushwork(), (255,243,210),(223,169,89),102),989)
        rule(page,1215)
        inscription(page,"北京　圆明园",69,19,1312)
    else:
        paste(page,gild(line("圆明园",181,43),(255,238,200),(232,192,131),203),981)
        rule(page,1139)
        inscription(page,"清代园林意象复原",66,16,1233)
    return page


if __name__=="__main__":
    if not BRUSH.is_file() or not SONG.is_file():
        raise SystemExit("Set YMY_BRUSH and YMY_SONG to your own Chinese font files, or use the two supplied PNGs.")
    proof = Image.new("RGB",(1280,1440))
    for j,(name,bg) in enumerate([("title","#082931"),("end","#050e12")]):
        image = draw(j==0)
        path = HERE/(name+".png")
        image.save(path)
        with Image.open(path) as layer:
            assert layer.size == SIZE and layer.mode == 'RGBA'
            l,t,r,b = layer.getchannel("A").getbbox()
            assert 200<l<CX<r<3640 and 100<t<1080<b<1800
            print(path.name, layer.mode, layer.size, (l,t,r,b))
            if "--proof" in sys.argv:
                frame = Image.new("RGBA",SIZE,bg)
                frame.alpha_composite(layer)
                thumb = frame.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
                proof.paste(thumb,(0,720*j))
    if "--proof" in sys.argv:
        proof.save(HERE/"proof.jpg",quality=95,subsampling=0)
