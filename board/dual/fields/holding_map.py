"""Plot worst steady sensor by independent locked phase using holding.py CSV."""
import argparse
import csv
import math
from pathlib import Path


def render(source, output):
    with source.open() as stream:
        data=[r for r in csv.DictReader(stream) if float(r['target_C'])==81]
    digest,={r['sha256'] for r in data}
    tiles={}
    for r in data:
        assert (float(r['pitch_mm']),float(r['sink_K_W']),float(r['ambient_C']))==(.5,.1,40)
        key=(float(r['bus_V']),float(r['off_A']),round(float(r['interface']),4))
        cell=(int(r['sector1']),int(r['sector2']))
        value=max(float(r['TH1_at30_C']),float(r['TH2_at30_C']))
        assert math.isfinite(value) and cell not in tiles.setdefault(key,{})
        assert (value<=81)==(r['capped_at_30']=='True')
        tiles[key][cell]=value
    assert len(tiles)==4
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 966" width="1040" height="966">',
         '<title>Peak steady thermistor pad average at each pair of shaft positions</title>',
         '<rect width="1040" height="966" fill="#f7f6f1"/>',
         '<g font-family="sans-serif" fill="#163448">']
    def label(x,y,s,size=16,anchor='start',extra=''):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" {extra}>{s}</text>')
    label(45,49,'Two joints holding 30 A each',32,extra='font-weight="bold"')
    label(45,81,'Hotter sensor in °C   /   40 °C ambient   /   0.10 K/W cooler   /   0.5 mm mesh   /   R   /   HOLD',18)
    tones=['#c9e8e0','#f9d99d','#983947']
    for x,c,s in zip([45,338,637],tones,['Below 78 °C','78 to below 81 °C','81 °C or more • shutdown range']):
        svg.append(f'<rect x="{x}" y="105" width="20" height="20" rx="3" fill="{c}"/>')
        label(x+30,121,s)
    phase=['A+','B+','C+','A−','B−','C−']
    for i,(bus,off) in enumerate([(50.4,.1),(60.3,.08)]):
        for j,(itf,name) in enumerate([(.1667,'Reference'),(.0968,'Thin')]):
            t=tiles[bus,off,itf]
            assert len(t)==36
            x,y=45+490*j,171+i*351
            label(x,y,f'{name}   /   {bus} V   /   {off*1000:g} mA sink',20,extra='font-weight="bold"')
            label(x,y+25,f'{sum(a>=81 for a in t.values())} of 36 pairs in shutdown range')
            for a,tag in enumerate(phase):
                label(x+26,y+84+a*40,tag,16,'middle')
                label(x+83+a*66,y+52,tag,16,'middle')
                for b in range(6):
                    v=t[a,b]
                    color=tones[int(v>=78)+int(v>=81)]
                    left,top=x+51+b*66,y+59+a*40
                    svg.append(f'<rect x="{left}" y="{top}" width="64" height="38" rx="3" fill="{color}"/>')
                    label(left+32,top+25,f'{v:.2f}',16,'middle','fill="white"' if v>=81 else '')
    label(45,878,'Rows show motor 1, columns show motor 2. Signs give current direction on the named phase.')
    label(45,905,'Colors use unrounded model results. Display precision does not imply sensor accuracy or a current rating.')
    label(45,938,'PCB SHA-256   '+digest,14,extra='font-family="monospace"')
    output.write_text('\n'.join(svg+['</g></svg>'])+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    render(a.source,a.output)
