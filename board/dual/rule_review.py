"""Identify each normally hidden warning on R. Keep names and copper checks separate."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re

from rule_audit import HERE, digest


def review(folder,bom):
    src = HERE/'kicad'
    assert digest(src)==json.loads((folder/'summary.json').read_text())['source_sha256']
    with bom.open() as f:
        parts={ref:(r[4].lower(),r[6]) for r in list(csv.reader(f))[1:] for ref in r[2].split() if r[2]!='(loose)'}
    erc=json.loads((folder/'erc.json').read_text())
    refs=[]
    for sheet in erc['sheets']:
        for issue in sheet['violations']:
            if issue['type']!='footprint_filter':
                continue
            fp=re.search(r'Assigned footprint \(([^)]+)\)',issue['description'])[1]
            ref=issue['items'][0]['description'].split()[1]
            assert parts[ref][0]==fp
            refs.append((ref,*parts[ref]))
    assert len(refs)==47 and len(set(refs))==35
    with (folder/'filters.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(('reference','footprint','order','warnings'))
        for key,n in sorted(Counter(refs).items()):
            w.writerow((*key,n))
    source=(src/'dual.kicad_pcb').read_text()
    items={re.search(r'\(uuid "([^"]+)"',obj)[1]:obj for obj in
           re.findall(r'^\t\((?:segment|via)\n(?:\t\t[^\n]*\n)+\t\)\n',source,flags=re.M)}

    def numbers(item,field):
        return tuple(map(float,re.search(r'\('+field+r' ([^\)]+)\)',item)[1].split()))

    def name(item):
        return re.search(r'\(net "([^"]+)"',item)[1]

    offsets=[]
    for issue in json.loads((folder/'drc.json').read_text())['violations']:
        assert issue['type']=='track_not_centered_on_via'
        a,b=[i['uuid'] for i in issue['items']]
        track,via=items[a],items[b]
        center=numbers(via,'at')
        start=min((numbers(track,k) for k in ['start','end']),key=lambda p:math.dist(p,center))
        distance=math.dist(start,center)
        radius=numbers(via,'size')[0]/2
        hole=numbers(via,'drill')[0]/2
        half=numbers(track,'width')[0]/2
        assert name(track)==name(via) and distance < radius and radius>hole
        # Along the centre line from via toward endpoint the overlap of
        # the endpoint disk and outer via disk is R+r-d (capped by both
        # diameters). This is NOT the width of conducting copper after drill.
        overlap=min(radius+half-distance,2*radius,2*half)
        offsets.append([name(via),*center,*start,2*radius,2*hole,2*half,distance,
                        radius-distance,overlap,a,b])
    assert len(offsets)==37
    with (folder/'endpoints.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(('net','via_x','via_y','end_x','end_y','diameter','drill','width',
                    'offset','center_inside_by','disk_overlap','track_uuid','via_uuid'))
        for row in sorted(offsets,key=lambda row:row[9]):
            w.writerow([round(v,6) if isinstance(v,float) else v for v in row])
    print('Minimum nominal center inset (mm)',min(r[9] for r in offsets))
    print('Minimum overlap of copper disks before drilling (mm)',min(r[10] for r in offsets))
    print('Footprint naming warnings',len(refs),'on',len(set(refs)),'components')
    print('HOLD. No drill tolerance, finished annulus, current or assembly qualification.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('audit',type=Path)
    cli.add_argument('bom',type=Path)
    args=cli.parse_args()
    review(args.audit,args.bom)
