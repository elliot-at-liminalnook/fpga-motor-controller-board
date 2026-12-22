"""Cycles and instruction counts of real control steps. Writes cycles.json.
Run: independent/commercial/bin/light python3 -B independent/commercial/studies/multiaxis/measure.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as B, count as K

NAMES = {100: 'joint step', 200: 'brushed joint step', 300: 'core maths only', 500: 'SimpleFOC loopFOC + move'}
REVE = {400: 'Revision E, 2 readings, plain', 401: 'Revision E, 2 readings, all extras', 402: 'Revision E, 75 readings, plain', 403: 'Revision E, 75 readings, all extras'}

def rows(marks, col):
    out = {}
    for k, v in sorted(B.spans(marks, col).items()):
        if k == 600: out['known answer (240)'] = max(v); continue
        if k in REVE: out[REVE[k]] = {'1': max(v)}; continue
        out.setdefault(NAMES[k // 100 * 100], {})[str(k % 100)] = max(v)
    return out

def measure():
    what = ('reve', 'sfoc'); r = {'label': 'our firmware around vendor and project control code, compiled with Arm GCC 15.2.1 and executed in emulators; no chip was used'}
    a = B.build('m4all', 'm4', what); m, res = B.m4(a)
    r['m4_cycles'] = rows(m, 1); r['m4_instructions'] = rows(m, 2); r['results'] = [res[k] for k in range(19)]; r['image_bytes'] = a[0].stat().st_size
    c = B.build('m4cordic', 'm4', ('cordic',)); m, _ = B.m4(c); r['g4_cordic_cycles'] = rows(m, 1)
    f = B.build('m4flash', 'm4', what, at=0x08000000); m, fr = B.m4(f); r['m4_flash_cycles'] = rows(m, 1)
    z = B.build('m4o3', 'm4', (), opt='-O3'); m, _ = B.m4(z); r['m4_O3_cycles'] = rows(m, 1)
    r['count'] = {}; r['count_results_equal'] = {}
    for core in ('m4', 'm33', 'm7'):
        b = a if core == 'm4' else B.build(core + 'all', core, what)
        m, cr = K.run(b[0].read_bytes(), b[1], b[2]['mark'], core); r['count'][core] = rows(m, 1); r['count_results_equal'][core] = [cr[k] for k in range(19)] == r['results']
    h, loop = B.host(); r['host_equal'] = [h[k] for k in range(19)] == r['results']; r['host'] = [h[k] for k in range(19)]; r['closed_loop'] = loop
    return r

if __name__ == '__main__':
    r = measure(); (B.HERE / 'cycles.json').write_text(json.dumps(r, indent=1) + '\n'); print(json.dumps({k: v for k, v in r.items() if k not in ('results', 'host')}, indent=0)[:9000])
