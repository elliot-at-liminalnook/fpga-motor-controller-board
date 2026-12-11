#!/usr/bin/env python3
"""Check the physical board file against the Rev A build notes.

The public JLCPCB limits used as a screen are recorded in MANUFACTURING.md.
A pass is never a substitute for a shop's confirmation. In particular the
0.2 mm holes under the driver are KiCad footprint pads, not routing vias.
They must be filled and capped too. Do not treat them as component leads.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import pcbnew

HERE = Path(__file__).resolve().parent
BOARD = HERE / 'kicad' / 'dual.kicad_pcb'
mm = pcbnew.ToMM
COPPER = {'F.Cu': .070, 'In1.Cu': .035, 'In2.Cu': .035, 'B.Cu': .070}


def add_stack(path, copper):
    """Nominal design stack, subject to fabricator review. Dielectrics
    sum to 1.39 mm and copper to 0.21 mm. Mask is additional."""
    layers = ['(layer "F.SilkS" (type "Top Silk Screen"))',
              '(layer "F.Paste" (type "Top Solder Paste"))',
              '(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))']
    for k, name in enumerate(COPPER):
        if k:
            kind, depth = ('core', .99) if k == 2 else ('prepreg', .2)
            layers.append(f'(layer "dielectric {k}" (type "{kind}") (thickness {depth}) (material "FR4"))')
        layers.append(f'(layer "{name}" (type "copper") (thickness {copper[name]*1000:.3f}))')
    layers += ['(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))',
               '(layer "B.Paste" (type "Bottom Solder Paste"))',
               '(layer "B.SilkS" (type "Bottom Silk Screen"))',
               '(copper_finish "ENIG")', '(dielectric_constraints no)']
    raw = path.read_text()
    if '(stackup' in raw or raw.count('(setup') != 1:
        raise ValueError('Add a stack exactly once to a fresh board')
    path.write_text(raw.replace('(setup', '(setup\n(stackup\n' + '\n'.join(layers) + ')'))


def check(path):
    path = Path(path)
    text = path.read_text()
    b = pcbnew.LoadBoard(str(path))
    setup = b.GetDesignSettings()
    fp = list(b.GetFootprints())
    smd = [p for f in fp for p in f.Pads() if p.IsOnLayer(pcbnew.F_Cu) and not p.GetDrillSize().x]
    pth = [p for f in fp for p in f.Pads() if p.GetDrillSize().x]
    tracks = [t for t in b.GetTracks() if not isinstance(t, pcbnew.PCB_VIA)]
    vias = [t for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
    stack = {layer: float(thick) for layer, thick in re.findall(
        r'\(layer "([^"]+\.Cu)"\s+\(type "copper"\)\s+\(thickness ([0-9.]+)\)', text)}
    marks = {f.GetReference(): tuple(mm(v) for v in f.GetPosition()) for f in fp if f.GetReference().startswith('FID')}
    assertions = {}
    def require(name, passed, message):
        assertions[name] = dict(pass_check=bool(passed), detail=message)

    require('copper', stack == COPPER and b.GetCopperLayerCount() == 4 and setup.m_HasStackup,
            f'Copper by layer in mm {stack}, expected {COPPER}')
    require('finish', '(copper_finish "ENIG")' in text and setup.GetBoardThickness() == pcbnew.FromMM(1.6),
            f'1.6 mm with ENIG, file thickness {mm(setup.GetBoardThickness())} mm')
    bad = [f.GetReference() for f in fp if f.GetLayer() != pcbnew.F_Cu]
    require('assembly', not bad, f'All parts on top. Exceptions {bad}')
    require('fill', setup.m_FillVias and setup.m_CapVias and
            all(v.GetFillingMode() != pcbnew.FILLING_MODE_NOT_FILLED and v.GetCappingMode() != pcbnew.CAPPING_MODE_NOT_CAPPED for v in vias),
            f'{len(vias)} vias. Require filling and copper caps. Include all thermal holes in the fabrication note.')
    area = 0
    if all(f'FID{i}' in marks for i in range(1, 4)):
        (x,y),(u,v),(p,q) = [marks[f'FID{i}'] for i in range(1,4)]
        area = abs((u-x)*(q-y)-(v-y)*(p-x))/2
    mark_ok = set(marks) == {f'FID{i}' for i in range(1,6)} and all(
        f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM and f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES
        and len(f.Pads()) == 1 and f.Pads()[0].GetSize().x == pcbnew.FromMM(1)
        and not f.Pads()[0].IsOnLayer(pcbnew.F_Paste) for f in fp if f.GetReference() in marks)
    require('alignment', mark_ok and area > 5000,
            f'Three global and two local 1 mm bare marks, global triangle {area:.0f} mm² (>5000), {marks}')
    min_trace = min((mm(t.GetWidth()) for t in tracks), default=0)
    drills = Counter(round(mm(v.GetDrillValue()),3) for v in vias)
    require('trace', min_trace >= .15, f'Smallest trace {min_trace} mm, multilayer 2 oz threshold 0.15 mm')
    require('drills', drills and min(drills) >= .15 and max(drills) <= .55,
            f'Via drill schedule in mm {dict(drills)}. Confirm finished diameter versus drill before ordering.')
    small = Counter((mm(min(p.GetSize())), p.GetParentFootprint().GetValue()) for p in smd if min(p.GetSize()) < pcbnew.FromMM(.25))
    rings = Counter((mm(p.GetDrillSize().x), mm(min(p.GetSize())-p.GetDrillSize().x)/2) for p in pth
                    if min(p.GetSize())-p.GetDrillSize().x < pcbnew.FromMM(.508))
    questions = [
        'Shop to confirm the 70/35/35/70 µm copper stack and 25 µm minimum via walls. The thermal calculation assumes both.',
        'Confirm the stencil and actual assembly clearances including the two fine-pitch sockets.',
    ]
    if small:
        questions.append(f'Pads below the 0.25 mm published minimum dimension (width, part) {dict(small)}. Confirm rectangular lands.')
    if rings:
        questions.append(f'Footprint holes with ring below 0.254 mm (hole, ring) {dict(rings)}. Confirm treatment as filled thermal vias.')
    return dict(checks=assertions, shop_review=questions)


def show(result):
    for name, row in result['checks'].items():
        print('  ', 'PASS' if row['pass_check'] else 'FAIL', name, row['detail'])
    for question in result['shop_review']:
        print('   OPEN', question)


if __name__ == '__main__':
    result = check(sys.argv[1] if len(sys.argv) > 1 else BOARD)
    if '--json' in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        show(result)
    sys.exit(0 if all(r['pass_check'] for r in result['checks'].values()) else 1)
