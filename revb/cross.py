from cases import check,ROOT
from host import decode
from control import packet
from integration import A,B
import subprocess,tempfile
from pathlib import Path

def run():
    state=(-2147483648,2147483647,-5,-80000000,30000,65535,255)
    vectors=[packet(k,254,j,65535,4294967295,slots) for k,x,y in [(1,A,B),(2,state,state)]
             for j,slots in enumerate([[None,x],[y,None],[x,y]])]
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'decode'
        subprocess.run(['c++','-std=c++17','-Wall','-Werror',ROOT/'decode.cpp','-o',exe],check=True)
        lines=subprocess.check_output([exe],input='\n'.join(v.hex() for v in vectors),text=True).splitlines()
        for v,line in zip(vectors,lines,strict=True):
            *fields,slots=decode(v)
            expected=fields+[value for s in slots for value in (s or ['-'])]
            check(line==' '.join(map(str,expected)),'independent decoder')
        check(subprocess.run([exe],input='00'*64,text=True).returncode==3,'invalid')
    return dict(captures=[v.hex() for v in vectors])
