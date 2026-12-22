"""Pinned, local-only adapter for Texas Instruments SLPM159A.

Never copy a supplier model or a generated deck into tracked evidence.
Accept only the reviewed archive and exact plain text member. Convert
capacitance tables to controlled sources for two independent simulators.
"""
import argparse
import hashlib
from contextlib import contextmanager
from unittest.mock import patch
import io
from pathlib import Path
import re
import tempfile
from zipfile import ZipFile
from . import sources as s, open_spice as o
from .open_spice import np,OUT,check,receipt,cc

URL='https://www.ti.com/lit/mo/slpm159a/slpm159a.zip'
SHA='f69721b50c6f76d3040729ee1a6af845bf62a40cb812a07c255ea3267597f03b'
MEMBER='CSD19536KTT.LIB'
LIB='0783420a27c99023e1407bed75f015569526205b045a3c5c2dfc490a489c3416'
ARCHIVE=s.CACHED/'slpm159a.zip'
INPUTS=[__file__,s.__file__,o.__file__,o.spice.__file__,o.upstream.__file__,
        'docs/rev-c/datasheet-log.md','docs/rev-e/INTERRUPT-TEST.md']


def archive(path=ARCHIVE):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size<50000,
          'need TI SLPM159A model, see --fetch')
    data=path.read_bytes()
    check(hashlib.sha256(data).hexdigest()==SHA,'changed archive')
    with ZipFile(io.BytesIO(data))as model:
        check(model.namelist().count(MEMBER)==1 and model.getinfo(MEMBER).file_size<60000,
              'archive change')
        raw=model.read(MEMBER)
    check(hashlib.sha256(raw).hexdigest()==LIB,'wrong device model')
    return raw.decode('cp1252')


def acquire():
    if not ARCHIVE.exists():
        s.CACHED.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=s.CACHED)as folder:
            path=Path(folder)/'incoming'
            s.fetch(dict(url=URL,type='data'),path)
            archive(path)
            ARCHIVE.hardlink_to(path)
    return archive()


def capacitors(text):
    result={}
    for name in ('cgd','cds'):
        section=text.split('.subckt\t'+name)[1].split('r2')[0].split('=')[1]
        values=re.findall(r'\(\s*(\S+)\s+(\S+)\s*\)',section)
        x,y=np.asarray(values,dtype='f8').T
        check(len(x)==559 and np.all(np.diff(x)>0.) and min(x)>0. and min(y)>0.,
             'unexpected table')
        result[name]=(x,y)
    return result


def charge(table,volts=50.):
    check(0.<=volts<=100.,'table limit')
    x,y=table
    points=np.r_[0.,x[x<volts],volts]
    return np.trapezoid(np.interp(points,x,y),points)


def reduce_table(table):
    # Greedy refinement on relative C. Include both end extrapolations.
    x,y=table
    ii=[0,len(x)-1]
    while True:
        estimate=np.interp(x,x[ii],y[ii])
        error=abs(estimate/y-1.)
        if max(error)<.02:break
        ii=sorted([*ii,int(np.argmax(error))])
    return x[ii],y[ii]


def storage(name,table,xyce):
    # The plain text device injects C(abs(Vds))*dVds/dt at internal
    # terminals. Use its integrated charge to avoid explicit derivatives.
    x,y=reduce_table(table)
    slopes=np.diff(y)/np.diff(x)
    delta=np.diff(np.r_[0.,slopes,0.])
    parts=[f'({y[0]*1.e9:.10g}*v(3,4)']
    for value,w in zip(x,delta,strict=True):
        if not w:continue
        # Paired ramps make an odd voltage-charge law. No pow on negatives.
        h=f'max(v(3,4)-{value:g},0)'
        k=f'max(-v(3,4)-{value:g},0)'
        parts.append(f'+({w*.5e9:.13g})*({h}*{h}-{k}*{k})')
    expr='\n+ '.join(parts)+')*1e-9'
    func='{'+expr+'}' if xyce else "'"+expr+"'"
    return (f'.subckt {name} 1 2 3 4\nCprobe 3 4 1f\n'
            f'Cstore 2 1 Q={func}\n.ends {name}')


def cards(text,temperature,xyce):
    """Use a small whitelist. Keep parasitics from the source text."""
    check(25.<=temperature<=125.,'model temperature')
    dt=temperature-25.
    raw=text.split('.SUBCKT csd19536ktt')[1]
    params=dict(re.findall(r'\.PARAM\s+(\w+)\s+(\S+)',raw))
    factor=1.+dt*(float(params['ptrc1'])+dt*float(params['ptrc2']))
    package=raw.split('.MODEL')[0].splitlines()[1:]
    lines=['.subckt csd19536ktt 1 2 3']
    for key in ('pwidthP','perimP'):
        lines.append(f'.param {key}={params[key]}')
    orders=[]
    for line in package:
        parts=line.strip().split()
        if not parts or parts[0].startswith(('*','.PARAM')):continue
        key=parts[0]
        orders.append(key)
        if key=='DBD':
            parts[3]='ktbody'
            parts[4]='area='+parts[4]
        if key=='M1':parts[5]='ktch'
        if key in ('RSB','R','RDD'):
            check(parts[-2]=='RTEMP','temperature model')
            parts=parts[:3]+[f'{float(parts[-1])*factor:.13g}']
        lines.append(' '.join(parts))
    check(' '.join(orders)=='M1 xcgd cgs xcds DBD LGG RGG RSB R RSP L RSL RDD RDP LDD',
          'unexpected netlist component')
    lines.append('.ends csd19536ktt')
    for name in ('NMOS','DBD'):
        entry=re.search(r'\.MODEL\s+'+name+r'\s+\w+\s*\(([^)]+)\)',raw)
        values=dict(re.findall(r'([A-Z0-9]+)\s*=\s*([-+.Ee0-9]+)',entry[1]))
        for number in values.values():check(np.isfinite(float(number)),'unexpected value')
        if name=='NMOS':
            check(values['LEVEL']=='7' and values['VERSION']=='3.2','unknown channel model')
            values['LEVEL']='9' if xyce else '49'
            if xyce:del values['VERSION']
            else:values['VERSION']='3.2.2'
        else:
            v=float(values['RS'])*(1.+float(values.pop('TRS1'))*dt)
            values['RS']=f'{v:.13g}'
        device='D' if name=='DBD' else 'NMOS'
        local='ktbody' if name=='DBD' else 'ktch'
        lines.append(f'.model {local} {device} (')
        lines.extend(f'+ {k}={v}'for k,v in values.items())
        lines[-1]+=')'
    for name,table in capacitors(text).items():
        lines.append(storage(name,table,xyce))
    return '\n'.join(lines)


def model(T,xyce):
    arg='.options device temp=' if xyce else '.temp '
    return f'{arg}{T:g}\n'+cards(archive(),T,xyce)


@contextmanager
def solvers():
    # ngspice can request more threads than OMP_NUM_THREADS. Limit the
    # OpenMP team as well. Keep all upstream isolation and output checks.
    invoke=o.spice.isolate
    def restrict(*args,**kw):
        kw['env']={**(kw.get('env') or {}),'OMP_THREAD_LIMIT':'1'}
        return invoke(*args,**kw)
    with patch.object(o.spice,'isolate',restrict),o.solvers() as programs:
        yield programs


def parts(T,xyce,resolution_ns=1.,ramp_ns=500.):
    body=model(T,xyce)+f"""
Vgate g 0 10
Ifwd 0 forward 100
Iback reverse 0 100
Xpos forward g 0 csd19536ktt
Xneg reverse 0 0 csd19536ktt
Brise drv 0 V={{25*(1-cos(3.141592653589793*min(time/{ramp_ns:.13g}e-9,1)))}}
Rdrive drv gen 2
Veye gen tip 0
Xcharge tip 0 0 csd19536ktt
"""
    out=['V(forward)','V(reverse)','V(tip)','I(Veye)']
    a,log=o.spice.solve('E transistor checks',body,out,(ramp_ns+150.)*1.e-9,
           resolution_ns*1.e-9,xyce,initial=False,method='gear',reltol=1.e-6)
    t,conduct,body,tip,I=np.array(a).T
    # Estimate leakage from the last plateau and subtract a linear ramp.
    close=t>(ramp_ns+120)*1.e-9
    leak=np.mean(I[close])
    qp=np.trapezoid(I,t)*1.e9
    result=dict(solver=log['solver'],temperature=T,ns=resolution_ns,ramp=ramp_ns,
        resistance_mohm=10.*conduct[-1],diode=-body[-1],leak_uA=leak*1.e6,
        gross_nC=qp,charge_nC=qp-np.trapezoid(leak*tip/50.,t)*1.e9,
        variation_uA=np.ptp(I[close])*1.e6,points=len(t))
    return result,log


def run(record=False,fetch=False):
    text=acquire() if fetch else archive()
    table=capacitors(text)
    data=[];logs=[]
    charges={key:charge(cap)*1.e9 for key,cap in table.items()}
    print('integrated nC',charges)
    with solvers()as info:
        for temp in (25.,125.):
            for step,ramp in ((1.,500.),(.5,500.),(1.,2000.)):
                for flag in (False,True):
                    row,log=parts(temp,flag,step,ramp)
                    print(row,log['warnings'],flush=True)
                    data.append(row);logs.append(log)
    files=cc.write('ktt',[('screen',data,False)],record)
    receipt('ktt',INPUTS,dict(solvers=info,logs=logs,url=URL,sha256=SHA,member=LIB,
            charge_nC=charges,implemented_nC={k:charge(reduce_table(v))*1.e9
                                             for k,v in table.items()}),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--fetch',action='store_true')
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
