"""Write sources.tsv: what was read, where from, and its hash. SPDX-License-Identifier: MIT
    python3 -I studies/legratio/sources.py        (from independent/commercial; needs the downloads in data/raw/legratio)"""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent; RAW = HERE.parents[1] / 'data/raw/legratio'; REV = 'https://www.revrobotics.com/rev-'; SO = 'https://www.omc-stepperonline.com/tg-series-'
S = {'cycloidal.pdf': 'https://arxiv.org/pdf/2410.16591', 'urs.pdf': 'https://arxiv.org/pdf/2202.12395', 'bhl.pdf': 'https://arxiv.org/pdf/2504.17249', 'compact.pdf': 'https://arxiv.org/pdf/2510.07197', 'compact.html': 'https://github.com/singhaman1750/COMPAct',
     'spry.html': 'https://github.com/bbokser/sprydrive', 'odri.html': 'https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware', 'lite.html': 'https://github.com/HybridRobotics/Berkeley-Humanoid-Lite',
     **{f'rev-{p}.html': f'{REV}{p}/' for p in ('21-2101', '21-2102', '21-2103', '21-2140', '25-2109')}, 'maxload.html': 'https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings', 'revfeat.html': 'https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/system-features',
     'wcpload.html': 'https://docs.wcproducts.com/welcome/gearboxes/planetaryx/general-info/load-ratings', 'tg90g10.html': SO + '90mm-10-1-planetary-gearbox-backlash-10-arc-min-for-servo-motors-tg90-g10',
     'tg60g10.html': SO + '60mm-10-1-planetary-gearbox-backlash-10-arc-min-for-servo-motors-tg60-g10', 'tg90g20.html': SO + '90mm-20-1-planetary-gearbox-backlash-15-arc-min-for-servo-motors-tg90-g20',
     'belt.pdf': 'https://fab.cba.mit.edu/classes/865.21/topics/mechanical_design/reference/BeltTensileProperties.pdf'}
rows = [(f, u, '2026-12-22', hashlib.sha256((RAW / f).read_bytes()).hexdigest()) for f, u in S.items()]
rows += [('docs/datasheets/revc/ple.pdf', 'Neugart PLE catalogue, pp. 20-23, already in the repository folder', '2026-12-22', hashlib.sha256((HERE.parents[3] / 'docs/datasheets/revc/ple.pdf').read_bytes()).hexdigest()),
         ('data/raw/rep-cost/shop.odriverobotics.com.json', 'ODrive shop listing saved by an earlier study: M8325s mounting', '2026-12-22', hashlib.sha256((HERE.parents[1] / 'data/raw/rep-cost/shop.odriverobotics.com.json').read_bytes()).hexdigest())]
(HERE / 'sources.tsv').write_text('file\tsource\tread\tsha256\n' + ''.join('\t'.join(r) + '\n' for r in rows)); print(len(rows))
