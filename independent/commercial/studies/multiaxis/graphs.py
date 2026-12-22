"""Reads the makers' torque-speed-current pictures into graphs.csv. The pictures stay in data/raw (not ours to redistribute).
Run after placing them in data/raw/multiaxis/graphs: independent/commercial/bin/light python3 -B independent/commercial/studies/multiaxis/graphs.py
Download each from https://emanual.robotis.com/assets/images/dxl/x/<path> (seen 2026-12-21)."""
import csv, hashlib, pathlib
HERE = pathlib.Path(__file__).resolve().parent; RAW = HERE.parents[1] / 'data/raw/multiaxis/graphs'
# servo: path, sha256 start, x pixel of torque 0 and of full scale, full-scale torque, y pixel of 0 and of full scale, full-scale speed, full-scale current
P = {'xc330-m288': ('x330/xc330-m288_performance_graph.png', 'd2edb699', 103.5, 548, .66, 440, 36.5, 80, 2.0),
     'xc330-t288': ('x330/xc330-t288_performance_graph.png', 'a2a1b24d', 103.5, 509.5, .70, 440.5, 36.5, 70, 1.0),
     'xc330-t181': ('x330/xc330-t181_performance_graph.png', '79576157', 102, 506.5, .40, 440.5, 36, 100, 1.0),
     'xm335-t323': ('x335/xm335-t323_performance_graph.jpg', '9784cb58', 102.5, 505.5, .80, 438.5, 36, 70, 1.0),
     'xm430-w350': ('xm430_w350_performance_graph.jpg', 'd1f1a030', 103.5, 507.5, 3.5, 440.5, 36.5, 50, 3.0)}

def read(name):
    from PIL import Image
    path, sha, x0, x1, tq, y0, y1, rpm, amp = P[name]; f = RAW / path.split('/')[-1]; b = f.read_bytes()
    if not hashlib.sha256(b).hexdigest().startswith(sha): raise ValueError(f'{f} is not the picture we read')
    im = Image.open(f).convert('RGB'); px = im.load(); out = []
    kinds = (('rpm', lambda r, g, b: max(r, g, b) < 90, rpm), ('A', lambda r, g, b: r > 150 and g < 80 and 50 < b < 160, amp))
    cols = {}
    for k, is_it, full in kinds:
        for x in range(int(x0) + 6, int(x1) - 2):
            ys = [y for y in range(int(y1) + 2, int(y0) - 3) if is_it(*px[x, y])]
            if ys and max(ys) - min(ys) < 14: cols.setdefault(x, {})[k] = full * (y0 - sum(ys) / len(ys)) / (y0 - y1)
    good = [(tq * (x - x0) / (x1 - x0), c['rpm'], c['A']) for x, c in sorted(cols.items()) if len(c) == 2]
    return good[::12] + ([good[-1]] if (len(good) - 1) % 12 else [])

if __name__ == '__main__':
    with open(HERE / 'graphs.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['servo', 'torque_Nm', 'rpm', 'supply_A', 'source'])
        for n in P:
            r = read(n); print(n, len(r), r[0], r[-1])
            for t, s, a in r: w.writerow([n, f'{t:.3f}', f'{s:.1f}', f'{a:.3f}', 'https://emanual.robotis.com/assets/images/dxl/x/' + P[n][0]])
