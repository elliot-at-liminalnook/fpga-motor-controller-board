#!/usr/bin/env python3
"""Crop the renders and save them to static/img, with their positions in src/art.json. Usage: pack.py RENDERS [screen]"""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(sys.argv[1]); R=Path(__file__).resolve().parents[2]; O=R/'static/img'; O.mkdir(parents=True,exist_ok=True)
op=lambda f:Image.open(D/f).convert('RGBA')
if sys.argv[2:]==['screen']:   # picture shown on the rendered monitor
    a=op('arm/hero.png'); W,H=1120,656; o=Image.new('RGBA',(W,H),'#1238d6'); d=ImageDraw.Draw(o)
    for i in range(-20,21): d.line([(W/2+i*42,H*.72),(W/2+i*150,H)],fill='#4764e6',width=3)
    for y in (.72,.75,.795,.86,.95): d.line([(0,H*y),(W,H*y)],fill='#4764e6',width=3)
    b=a.crop(a.getbbox()); b=b.resize((900,900*b.height//b.width)); o.alpha_composite(b,(110,H-b.height-60)); o.convert('RGB').save(D/'screen-in.png'); sys.exit()
def union(ims,pad=3):
    b=[i.getchannel('A').point(lambda v:255*(v>8)).getbbox() for i in ims]; w,h=ims[0].size
    return max(0,min(x[0] for x in b)-pad),max(0,min(x[1] for x in b)-pad),min(w,max(x[2] for x in b)+pad),min(h,max(x[3] for x in b)+pad)
def save(i,n,q=84): i.save(O/f'{n}.webp',quality=q,method=6)
art=dict(motors={},arm={},stills={})
for k,period in dict(large=360/7,medium=360/7,hub=72,flat=360/7,servo=90).items():
    fs=sorted(D.glob(f'f-{k}-??.png')); assert len(fs)==16,(k,len(fs)); I=[Image.open(f).convert('RGBA') for f in fs]; b=union(I); w,h=b[2]-b[0],b[3]-b[1]; s=min(1,440/max(w,h)); w,h=round(w*s),round(h*s)
    strip=Image.new('RGBA',(w*16,h))
    for n,i in enumerate(I): c=i.crop(b).resize((w,h),Image.LANCZOS); strip.paste(c,(w*n,0)); n or save(c,f'motor-{k}')
    save(strip,f'turn-{k}',72); art['motors'][k]=dict(w=w,h=h,n=16,period=round(period,4))
L={n:op(f'hand-{n}.png') for n in ('base','left','load','right','bar')}; b=list(union(list(L.values()))); b[1]=round(L['base'].height*.105)
for n,i in L.items(): save(i.crop(b),f'cup-{n}')
art['cup']=dict(w=b[2]-b[0],h=b[3]-b[1],travel=round(100*.9613*13/224*L['base'].width/(b[2]-b[0]),3))   # percent of width for 13 mm of finger travel
for n in ('base','up','fore','tool','face','post','obj'):
    i=op(f'arm/{n}.png'); s=i.width/720; b=union([i]); save(i.crop(b),f'arm-{n}',86); art['arm'][n]=[round(v/s,2) for v in (b[0],b[1],b[2]-b[0],b[3]-b[1])]
I=[op(f'arm/spring{j}.png') for j in range(10)]; b=union(I); w,h=b[2]-b[0],b[3]-b[1]; strip=Image.new('RGBA',(w*10,h))
for n,i in enumerate(I): strip.paste(i.crop(b),(w*n,0))
save(strip,'arm-spring',86); art['arm']['spring']=[round(v/s,2) for v in (b[0],b[1],w,h)]; art['pose']=json.load(open(D/'arm/arm-pose.json'))
for n,f,q in (('bubble','bubble.png',560),('circuit','circuit.png',560),('screen','screen.png',560),('robot','arm/hero.png',640)):
    i=op(f); i=i.crop(union([i])); i.thumbnail((q,q),Image.LANCZOS); save(i,n); art['stills'][n]=i.size
json.dump(art,open(R/'src/art.json','w'),separators=(',',':')); print(sum(f.stat().st_size for f in O.glob('*.webp'))//1024,'KB'); print(json.dumps(art)[:900])
