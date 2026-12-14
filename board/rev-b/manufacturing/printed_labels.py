"""Read the finished assembly PDF. Match red dots and label boxes to the index.

Poppler emits the vector paths in page points, before the common fit to an
integer-size SVG viewport. Use the nominal board outline to recover the tile's
origin and scale. Bounds are text boxes, not claims about printer resolution.
"""
from collections import defaultdict
from itertools import combinations
import math
import re
import subprocess
import xml.etree.ElementTree as xml


def require(condition,message):
    if not condition:
        raise ValueError(message)


def values(raw):
    return [float(k) for k in re.findall(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?',raw)]


def tile(sheet,page):
    number=str(page)
    svg=xml.fromstring(subprocess.check_output(['pdftocairo','-f',number,'-l',number,
                                                '-svg',sheet,'-'],timeout=30))
    border=[]
    dots=[]
    transforms=set()
    for path in svg.findall('.//{*}path'):
        if not path.get('stroke-width'):
            continue
        raw=path.get('d','')
        xy=values(raw)
        if not xy or len(xy)%2:
            continue
        if 'C' not in raw:
            xs,ys=xy[::2],xy[1::2]
            w,h=max(xs)-min(xs),max(ys)-min(ys)
            if w>1500 and h>1400 and abs(w/h-294./242.)<1.e-5:
                border.append((min(xs),min(ys),w/294.))
                transforms.add(path.get('transform'))
        else:
            fill=path.get('fill','')
            rgb=[round(v*2.55 if '%' in fill else v) for v in values(fill)]
            if rgb!=[157,48,36]:
                continue
            require(len(xy)==14 and raw.count('C')==2 and abs(xy[7]-xy[1])<.01 and
                    path.get('fill-opacity','1')=='1','Unrecognized pin mark on page '+number)
            dots.append(((xy[0]+xy[6])*.5,xy[1],abs(xy[0]-xy[6])*.5))
            transforms.add(path.get('transform'))
    require(len(border)==len(transforms)==1,'Cannot register assembly page '+number)
    return *border[0],dots


def marked(r):
    return r['action'] in ('fit','omit') and (r['ref'][0] in 'UQJLYD' or r['code']=='B40910A0107M100')


def labels(sheet,rows):
    text=xml.fromstring(subprocess.check_output(['pdftotext','-bbox','-raw',sheet,'-'],timeout=90))
    pages=text.findall('.//{*}page')
    require(len(pages)==17,'Expected 16 assembly cells plus cover')
    errors=[]
    gaps=[]
    seen=set()
    context=0
    for n in range(2,18):
        x,y,k,dots=tile(sheet,n)
        words=defaultdict(list)
        for a in pages[n-1].findall('.//{*}word'):
            left,top,right,bottom=(float(a.get(t)) for t in ('xMin','yMin','xMax','yMax'))
            if left<1050:  # Exclude the right-hand lookup key.
                words[a.text].append((left,top,right,bottom))
        boxes={}
        marks=[]
        for r in rows:
            if int(r['page'])!=n:
                continue
            ref=r['ref']
            require(ref not in seen and len(words[ref])==1,'Missing or duplicate body label '+ref)
            seen.add(ref)
            boxes[ref]=words[ref][0]
            a,b,c,d=boxes[ref]
            tx,ty,w,h=(float(r['body_'+key+'_mm']) for key in 'xywh')
            require(abs(((a+c)/2-x)/k-tx)<w/2 and abs(((b+d)/2-y)/k-ty)<h/2,
                    'Printed label outside its body '+ref)
            # The drawing marks polarized bulk capacitors and six device groups.
            if marked(r):
                u,v=(float(r['pin1_'+key+'_mm']) for key in 'xy')
                require(dots,'Missing pin 1 mark at '+ref)
                err,i=min((math.hypot((a-x)/k-u,(b-y)/k-v),i) for i,(a,b,_) in enumerate(dots))
                px,py,radius=dots.pop(i)
                # Vector coordinates round to 1/256 pt. Allow 3 µm in board
                # coordinates at the least magnified view, including registration.
                require(err<=.003 and abs(radius/k-.16)<=.003,'Wrong pin 1 mark at '+ref)
                errors.append(err)
                marks.append((ref,px,py,radius))
        # A neighbor may appear in pale context outside its home cell. Match
        # each extra dot once, without giving it credit for the home drawing.
        neighbors={r['ref']:r for r in rows if int(r['page'])!=n and marked(r)}
        for px,py,radius in dots:
            err,ref=min((math.hypot((px-x)/k-float(r['pin1_x_mm']),
                                     (py-y)/k-float(r['pin1_y_mm'])),s)
                        for s,r in neighbors.items())
            require(err<=.003 and abs(radius/k-.16)<=.003,'Unexpected pin 1 mark on page '+str(n))
            neighbors.pop(ref)
            context+=1
            marks.append((ref,px,py,radius))
        for (r,(a,b,c,d)),(s,(e,f,g,h)) in combinations(boxes.items(),2):
            require(max(a,e)>=min(c,g) or max(b,f)>=min(d,h),'Overprinted labels '+r+' '+s)
        for ref,px,py,radius in marks:
            for other,(a,b,c,d) in boxes.items():
                gap=(math.hypot(max(a-px,px-c,0),max(b-py,py-d,0))-radius)/k
                require(gap>0,'Label '+other+' overlaps pin 1 at '+ref)
                gaps.append(gap)
    require(len(seen)==len(rows) and errors,'Incomplete assembly pages')
    return dict(printed_pin1=len(errors),context_pin1=context,max_dot_error_mm=round(max(errors),5),
                min_dot_label_gap_mm=round(min(gaps),5))
