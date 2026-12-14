"""Read a pinned *text* snapshot of MPAT. Never import or execute it."""
import argparse
from hashlib import sha1
import json
import re
from pathlib import Path
from revc.held import HERE,WORK,digest,canonical,need

LOC=WORK/'public'
OUT=HERE/'reference/mjbots/points.json'
REV='dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5'
TREE='90f347cb25e2c052267887e1bb80a350e4126252fa6b8f7320dcd61a5a75b83f'
PIN='27ad87b9dad789a2865a5415285da64cb21a896e53ce6201c9192573cea8cfc2'


def data(folder=LOC):
    path=folder/'moteus-tree.json'
    need(digest(path)==TREE,'Unexpected source register')
    tree=json.loads(path.read_text())
    need(tree['sha']==REV and not tree['truncated'],'Unexpected upstream commit')
    files=['docs/mpat.html','fw/foc.h','fw/fet_thermal_model.h','docs/reference/hardware.md','LICENSE']
    expected={row['path']:row['sha'] for row in tree['tree'] if row['path'] in files}
    info=dict(url='https://github.com/mjbots/moteus',authors='mjbots Robotic Systems, LLC',
              commit=REV,license='Apache-2.0',hashes={},devices={})
    for name in files:
        path=folder/('mj-'+Path(name).name)
        content=path.read_bytes()
        need(sha1(f'blob {len(content)}\0'.encode()+content).hexdigest()==expected[name],
             'Blob mismatch '+name)
        info['hashes'][name]=digest(path)
    need(info['hashes']['docs/mpat.html']==PIN,'Analysis source mismatch')
    need(info['hashes']['LICENSE']==digest(OUT.parent/'LICENSE'),'License changed')
    src=(folder/'mj-mpat.html').read_text()
    for model in ('C1','N1','X1'):
        section=src.split('class Moteus'+model+' extends MoteusController {')[1].split('\nclass ')[0]
        def token(field):
            return float(re.search(r'\b'+field+r':\s*([0-9.]+),',section)[1])
        def grid(field):
            text=re.search(r"'"+field+r"'\s*:\s*(\[[0-9.,\[\]\s]*?\])\s*,\s*(?:'|\})",section)[1]
            # Accept numbers only. Handle JavaScript decimal literals like .6.
            return json.loads(re.sub(r'(?<![\d])\.(?=\d)','0.',text))
        model_data={key:token(key) for key in ['maxTemp','maxJunctionTemp','maxCurrent','maxVoltage',
                    'P_l_W','V_l','P_h_W','V_h','defaultPwm']}
        cooling={}
        for mode,res,cap,watts in re.findall(
                r"'([\w]+)'\s*:\s*\{R:\s*([.0-9]+),\s*C:\s*([.0-9]+),\s*P:\s*([.0-9]+)\}",section):
            cooling[mode]=[float(x) for x in [res,cap,watts]]
        need('none' in cooling and 'max' in cooling,model+' cooling data')
        volts,rates=grid('voltages'),grid('pwms')
        grids=[grid(k) for k in ['k0','k1','k2']]
        # Store derived losses at three trial current levels per operating
        # point. Reconstruct the polynomial independently in commercial.py.
        amp=10 if model=='C1' else 30
        points=[]
        for i,hz in enumerate(rates):
            if hz>30000:
                continue
            for j,v in enumerate(volts):
                k0,k1,k2=[g[i][j] for g in grids]
                loss=[round(k0+k1*a+k2*a*a,8) for a in (0.,amp*.5,amp)]
                points.append([hz,v,*loss])
        model_data.update(cooling=cooling,loss_points=points,grid_current_A=amp)
        info['devices'][model.lower()]=model_data
    return canonical(info)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=LOC)
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    points=data(a.folder)
    if a.record:
        OUT.write_text(points)
    else:
        need(points==OUT.read_text(),'Review the public input data')
    print('Pinned data matched',REV)
