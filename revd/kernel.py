"""Build isolated D extensions around the pinned C simulation code."""
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess
import tempfile
import ctypes as ct
from . import study as T
from revc.force import finger
from revc.held import digest
from .profile import B

SIM=B.HERE/'sim'


def manifest(name):
    return T.pack(dict(kernel=digest(Path(__file__)),source=digest(T.HERE/(name+'.cpp')),
                C=B.manifest('sim'),flags=finger.OPTIONS))


def copy_thermal(folder):
    # Permit re-evaluation of winding resistance and pad modulus. All
    # behavioral changes live in duty.cpp. Never modify the C sources.
    for name in ('control.hpp','measure.hpp','plant.hpp'):
        s=(SIM/name).read_text()
        if name=='plant.hpp':
            for old,new in [('const double h,ratio,mass,R,phase,step,pad_k;',
                           'double h,ratio,mass,R,phase,step,pad_k;'),
                           ('const double cushion=w.face_stiff;', 'double cushion=w.face_stiff;'),
                           ('const touch::Relax rc;','touch::Relax rc;')]:
                T.require(s.count(old)==1,'changed C thermal interface')
                s=s.replace(old,new)
        (folder/name).write_text(s)


def location(name,info):
    return T.OUT/'build'/hashlib.sha256(info.encode()).hexdigest()[:24]/(name+'.so')


def build(name):
    T.require(name in ('duty','gate','sample'),'unknown target')
    info=manifest(name)
    target=location(name,info)
    stamp=target.parent/'sha256'
    target.parent.mkdir(exist_ok=True,parents=True)
    if not target.is_file() or not stamp.is_file() or digest(target)!=stamp.read_text():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            here=Path(tmp)
            (here/'m4').mkdir()
            for filename in ('step.c','execute.hpp'):
                (here/'m4'/filename).write_bytes((finger.M4/filename).read_bytes())
            finger.carry(here)
            (here/'m4/step.c').rename(here/'carried.inc')
            if name=='duty': copy_thermal(here)
            if name=='sample': copy_sampled(here)
            subprocess.run(['nice','-n','12',*finger.OPTIONS,'-I',str(here),'-I',str(SIM),
                    str(T.HERE/(name+'.cpp')),'-o',target.name],cwd=tmp,timeout=300,check=True)
            T.require(info==manifest(name),'changed during build')
            (here/target.name).replace(target)
            stamp.write_text(digest(target))
        (target.parent/'inputs.json').write_text(info)
    return target


def copy_sampled(here):
    # Keep all edits inside a temporary include tree. Force a human
    # review if the intervention site no longer matches exactly.
    for name in ('main.cpp','pair.hpp','control.hpp','measure.hpp','plant.hpp'):
        s=(SIM/name).read_text()
        if name=='plant.hpp':
            for a,b in (
                ('struct Motor {','struct Motor {\n    sam::Sensor sensor;'),
                ('Vector raw=quantize(input.request,bus);',
                 '''Vector raw=quantize(input.request,bus);
        require(dc,"brushed sampling trial only");
        if(!halt && !input.inhibited) raw.a=sensor.drive(raw.a,amps.a,dt/carrier);'''),
                ('const auto trace=pulse.apply(amps.a,emf/R);',
                 '''sensor.step(pulse,k,refine,ticks,amps.a,emf/R,h);
                const auto trace=pulse.apply(amps.a,emf/R);'''),
                ('z.digital=code;', 'measured.a=sensor.convert(measured.a);\n        z.digital=code;')):
                T.require(s.count(a)==1,'changed sample site')
                s=s.replace(a,b)
        (here/name).write_text(s)


@lru_cache
def native(name):
    so=location(name,manifest(name))
    T.require(so.is_file() and digest(so)==(so.parent/'sha256').read_text(),
              'build D '+name+' under team/q')
    return ct.CDLL(str(so))
