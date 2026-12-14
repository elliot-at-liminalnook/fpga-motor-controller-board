"""Validate actual power-transistor masks and source copper, including pours."""
import json
import sys
from inventory import BOARD,DESIGN,OUT,HERE,digest,table,write
from ti import checked_file

sys.path.insert(0,str(DESIGN/'independent'))
sys.path.insert(0,str(DESIGN/'fields'))


def copper(parts,cache):
    """A shared mask window must expose a continuous conductor of the right net."""
    from stencil import outline
    import shapely as sh
    filled={}
    rows=[]
    for ref,f in sorted(parts.items()):
        pads={p['pin']:p for p in f['pads'] if p['pin']}
        gates=[pads['1']['net']]
        sources=list({pads[str(k)]['net'] for k in range(2,9)})
        if len(sources)!=1:
            raise ValueError('Split transistor source nets')
        nets=gates+sources+[pads['9']['net']]
        mask=sh.union_all([outline(p,f['deg'],p['mask_margin_mm']) for p in f['pads']
                           if 'F.Mask' in p['layers']],grid_size=.000001)
        if len(sh.get_parts(mask))!=3:
            raise ValueError(ref+' needs three distinct solder regions')
        for key,n,net in zip(('gate','source','drain'),('1','2','9'),nets,strict=True):
            pad=pads[n]
            region,=[g for g in sh.get_parts(mask) if g.contains(sh.Point(pad['x'],pad['y']))]
            if net not in filled:
                filled[net]=cache.read(net).layers[0]
                sh.prepare(filled[net])
            # Only clip locally. Snap the polygon arithmetic to the 1 nm
            # native board coordinate step before testing for exposed gaps.
            top=sh.clip_by_rect(filled[net],*(region.buffer(.2).bounds))
            if not top.is_valid:
                top=sh.make_valid(top)
            missing=sh.difference(region,top,grid_size=.000001).area
            rows.append(dict(ref=ref,terminal=key,net=net,opening_mm2=round(region.area,8),
                             missing_mm2=round(missing,9)))
    return rows


def run(folder):
    from metal import Cache
    from transistor_pdf import replay,defect
    doc=json.loads((folder/'reconciliation.json').read_text())
    if doc['mismatches'] or doc['board_sha256']!=digest(BOARD):
        raise ValueError('Stale transistor measurement')
    ref=checked_file(json.loads((HERE/'maker-sources.json').read_text())['HSOF8-1'])
    parts={k:v for k,v in json.loads((folder/'board.json').read_text()).items() if v['mpn']=='IPT067N20NM6ATMA1'}
    audit=replay({k:v['pads'] for k,v in parts.items()},ref)
    audit.update(board_sha256=doc['board_sha256'],old_rows_detected=bool(defect(next(iter(parts.values()))['pads'])))
    checks=copper(parts,Cache())
    table(folder/'toll-copper.csv',checks)
    problems=[q for q in checks if q['missing_mm2']>0.]
    audit.update(copper_gaps=problems)
    write(folder/'toll.json',audit)
    bad=[k for k,v in audit['results'].items() if not v['passed']]
    print('Maker vector row counts from leads',audit['rows_from_leads'])
    print('Incorrect packages',bad,'openings without complete copper',len(problems),problems[:2])
    if bad or problems or not audit['old_rows_detected']:
        raise ValueError('Power-device stencil, mask or exposed copper needs correction')
    return audit


if __name__=='__main__':
    run(OUT/'live')
