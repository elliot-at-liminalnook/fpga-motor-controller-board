"""Read two actual Bourns inductance plots independently of the circuit.

Interpret the blue trace as small-signal differential inductance versus
DC current. Do not infer a curve beyond the manufacturer's horizontal axis.
"""
import json
import math
import re
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
from inventory import HERE
from ti import checked_file


# Document, page, approximate lower left (PDF points from top), axis
# maxima in A and µH. Caption and drawing geometry guard the page choice.
CHARTS={
    'SRP4020TA-R47M':('srp4020ta',2,84.,385.,12.,.8),
    'SRP7028A-6R8M':('srp7028a',3,414.,488.,10.,10.)}


def points(path):
    a,b,c,d,x,y=map(float,path.get('transform')[7:-1].split(','))
    if (a,b,c,d)!=(1.,0.,0.,-1.):
        raise ValueError('Changed chart transform')
    values=re.findall(r'[-+]?(?:\d*\.)?\d+(?:[eE][+-]?\d+)?',path.get('d'))
    return np.array(values,dtype=float).reshape(-1,2)*[a,d]+[x,y]


def bezier(frame,control,amps,uH):
    x0,y0=frame.min(axis=0)
    x1,y1=frame.max(axis=0)
    if (len(control)!=4 or abs(control[0,0]-x0)>.4 or abs(control[-1,0]-x1)>.4
            or control[:,1].min()<=y0 or control[:,1].max()>=y1):
        raise ValueError('Wrong curve or axes')
    t=np.linspace(0.,1.,1025)
    xy=np.column_stack(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))@control
    # Normalise to the plotted endpoints. The line width exceeds the
    # horizontal endpoint mismatch to the graph's rectangular outline.
    i=(xy[:,0]-xy[0,0])*amps/(xy[-1,0]-xy[0,0])
    l=(y1-xy[:,1])*uH/(y1-y0)
    if np.any(np.diff(i)<=0.) or np.any(np.diff(l)>1.e-6):
        raise ValueError('Expected one falling inductance line')
    return i,l


def chart(code):
    key,k,x,y,amps,uH=CHARTS[code]
    info=json.loads((HERE/'maker-sources.json').read_text())[key]
    file=checked_file(info)
    def page(cmd,fmt):
        return ET.fromstring(subprocess.check_output([cmd,fmt,'-f',str(k),'-l',str(k),str(file),'-']))
    label,=[p for p in page('pdftotext','-bbox').iter() if p.get('xMin') and p.text==code]
    if abs((float(label.get('xMin'))+float(label.get('xMax')))/2-x-53.)>4. or \
       not 74.<y-float(label.get('yMin'))<86.:
        raise ValueError('Wrong caption')
    axes=[]
    curves=[]
    for p in page('pdftocairo','-svg').iter():
        if not p.tag.endswith('path') or not p.get('stroke-width') or not p.get('transform'):
            continue
        width=float(p.get('stroke-width'))
        if .70<width<.75:
            data=points(p)
            if abs(data[:,0].min()-x)<1. and abs(data[:,1].max()-y)<1.:
                axes.append(data)
        if .90<width<.96 and p.get('stroke','').startswith('rgb(22.'):
            data=points(p)
            if abs(data[0,0]-x)<1. and y-70.<data[0,1]<y:
                if p.get('d').count('C')!=1:
                    raise ValueError('Expected one cubic')
                curves.append(data)
    frame,=axes
    trace,=curves
    xs,ys=bezier(frame,trace,amps,uH)
    return xs,ys,dict(source=info['url'],page=k,sha256=info['sha256'],axis_A=amps,
                       axis_uH=uH,stroke_uH=.94*uH/np.ptp(frame[:,1]),control=trace.tolist())


def evaluate(code,nominal,isat):
    i,l,meta=chart(code)
    bound=meta['axis_A']
    if not math.isclose(i[-1],bound) or not 0.<isat<=bound:
        raise ValueError('Isat outside chart')
    def value(amp):
        if not 0.<=amp<=bound:
            raise ValueError('Outside inductor data')
        return float(np.interp(amp,i,l))
    if not .9*nominal<value(0.)<1.1*nominal:
        raise ValueError('Unexpected zero-current inductance')
    meta.update(zero_uH=value(0.),Isat_A=isat,at_Isat_uH=value(isat),
                reduction_pct=100.*(1.-value(isat)/value(0.)),at_end_uH=value(bound))
    return value,meta
