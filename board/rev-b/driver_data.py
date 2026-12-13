"""Calculate one-point source-resistance estimates from TI's static I/V tables."""
from zipfile import ZipFile
from hashlib import sha256
import re
import numpy as np
from references import CACHE,capture
from design import OUT,table


KEY='sbam315a'
HASH='46f3541e4ad566a6b1d9fd3008a8090746fa8d3d41188088652edc4837bf79d8'
URL=f'https://www.ti.com/lit/mo/{KEY}/{KEY}.zip'


def source():
    path=CACHE/'revb-models'/(KEY+'.zip')
    if not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        tmp=path.with_suffix('.pending')
        code=capture('curl','--proto','=https','--max-time','20','--max-filesize','100000',
                     '-fsS','-o',tmp,'-w','%{http_code}',URL)
        assert code=='200' and sha256(tmp.read_bytes()).hexdigest()==HASH
        tmp.rename(path)
    assert sha256(path.read_bytes()).hexdigest()==HASH
    with ZipFile(path) as model:
        payload=model.read('AMC1306M25_IBIS/amc1306m25.ibs').decode('ascii')
    assert re.search(r'\[Component\]\s+AMC1306M05DWV',payload)
    return re.split(r'\[Model\]\s+data_3p3',payload)[1].split('[Model]')[0]


def screen():
    data=source()
    fields=[]
    for direction in ['Pullup','Pulldown']:
        iv=data.split('['+direction+']\n') if '\r\n' not in data else data.replace('\r','').split('['+direction+']\n')
        nums=iv[1].split('[')[0].splitlines()
        points=np.array([list(map(float,line.split())) for line in nums if line.strip() and not line.startswith('|')])
        assert points.shape==(99,4) and np.all(np.diff(points[:,0])>0)
        for offset in [.02,.4,1.]:
            r=offset/np.abs([np.interp(offset,points[:,0],column) for column in points.T[1:]])
            fields.append([direction,offset,*np.round(r,4)])
    table(OUT/'electrical/modulator-drive.csv','Direction Drop_V Nominal_ohm Weak_ohm Strong_ohm',fields)
    a=np.array([row[2:] for row in fields])
    assert 22<a.min()<23 and 59<a.max()<61
    print('TI output resistance estimates for the 3.3 V model, ohms',a.min(),a.max())
    return a


if __name__=='__main__':
    screen()
