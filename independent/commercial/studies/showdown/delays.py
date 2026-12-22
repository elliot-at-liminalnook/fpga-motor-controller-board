"""How late a moteus c1 takes force commands sent every 0.25 ms, as extra delays for the finger simulation. SPDX-License-Identifier: MIT
bin/light python3 -B -m independent.commercial.studies.showdown.delays   (repository root, PYTHONPATH=.; needs studies/image/results/delays.json)
The emulator ran the vendor's program: one torque command with a question every 0.25 ms, 4,000 for each firmware. The finger study gives
sensor, helper computer, wire and drive 0.25 ms together. Here the drive's typical stock reply fits in that; only slower ones come later."""
import json
import numpy as np
from independent.commercial.studies.showdown import show as S

NAME = {('stock', 30000): 'stock, 30 kHz', ('stock', 20000): 'stock, 20 kHz', ('full', 25000): 'full image, 25 kHz', ('full', 20000): 'full image, 20 kHz'}
if __name__ == '__main__':
    d = json.loads((S.TOP / 'studies/image/results/delays.json').read_text()); q = {n: [] for n in NAME.values()}
    for r in d['rows']: q[NAME[r['image'], r['pwm_arg']]] += r['delays_us']
    base = float(np.median(q['stock, 30 kHz'])); out = {n: [int(max(0, x - base)) for x in v] for n, v in q.items()}; out['every command 0.2 ms late'] = [200]
    (S.HERE / 'delays.json').write_text(json.dumps(dict(label='vendor code executed in the image study\'s emulator; time on the bus wire not included', images=d['images'], typical_stock_reply_us=base, lists=out)).replace('], "', '],\n"') + '\n')
    for n, v in out.items(): print(n, len(v), 'late', np.mean(np.array(v) > 0).round(3), 'max', max(v))
