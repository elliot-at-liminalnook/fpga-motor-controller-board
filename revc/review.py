"""Build the offline joint, power and installation review from recorded experiments.

The full calculation is still authoritative. Reading the page checks the compact
archive and source bindings. Only --require-traces also resamples every raw file.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VIEW = HERE / 'view'
EVIDENCE = HERE / 'evidence'
DEST = ROOT / 'docs/rev-c/review.html'
MANIFEST = EVIDENCE / 'review.json'
START = '<script id="recording" type="application/json">'
END = '</script>'
BASE = 'a8ad32af9b6b2684886a4d54a7fd67173bed9036'
MOTIONS = {
    'gearbox': ('gearbox', 'gearbox-motion', (
        'g12_free g8_free g12_gravity g8_gravity g12_wall g8_wall g12_hard g8_hard '
        'g12_slow_wall g12_disturbance g12_disturbance_no_feedback '
        'g12_play15 g8_play15 g12_wrong g12_tiny_wrong g12_disconnect g12_power g12_hot'
    ).split()),
    'hold-position': ('held_motion', 'hold-position-trial', (
        'g12_gravity_b1000 g8_gravity_b1000 g8_low_eta_b0 g8_low_eta_b1000 g12_lost_b1000'
    ).split()),
    'motion': ('motion', 'motion', 'P_free arm_free H_free P_wall arm_wall H_wall'.split())
}
# Units are integer counts per SI unit, with frame number (20 kHz) as motion time.
COMMON = dict(frame=1, live=1, lease=1, valid=1, contact=10000, measured=10000, failed=1)
DRIVE = dict(motor=1000000, output=1000000, w=10000, transmitted=10000, command=10000,
             accepted=10000, indicated=10000, iq=10000, phase=10000, dc=10000,
             regen=10000, u=1, v=1, z=1, flags=1, limited=1)
MOTION = {**COMMON, **{f'{a}_{k}': v for a in 'ab' for k, v in DRIVE.items()}}
POWER = dict(us=1000, V=10000, bulk_A=1000, line_A=1000, sense_V=10000,
             conductance_S=1000000, veto=1, grant=1, live=1, gates=1, q_A=1000,
             q_B=1000, phase_A_U=1000, phase_B_U=1000, dump_J=100000, port_J=100000)
MOTION_METRICS = ('axis stroke_rad duration_ms end_rad off_ms bad_ms flags rms_mrad '
                  'settled_ms end_rms_mrad winding_peak_A contact_peak_Nm hit_ms '
                  'net_J returned_J gravity_Nm bump_Nm').split()
POWER_METRICS = ('when duration A B supply dump ov uv sample veto clock contact_us monitor '
                 'min_V max_V end_V last_us trip_us drop_us limit_us peak_phase_A dump_J '
                 'grant live prior_W prior_line_A').split()
INSTALL = {
    'economics-robots': ('name robots axes cells gear adapter_USD installed_USD installed_g '
                         'instrument_USD support_USD instrument_g support_g').split(),
    'containment-groups': ('name axes sections assignment needed unique_masks regional_max_axes '
                           'regional_max_pairs supply_or_local_max_axes supply_or_local_max_pairs '
                           'single_masks_both double_masks double_masks_both').split(),
    'containment-power': ('name axes window gear sections urgent available_per_section_A '
                          'steady_per_section_A urgent_per_section_A available_phase_A '
                          'total_delta_g total_delta_USD').split()
}


def check(test, message):
    if not test:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')


def sha(body):
    return hashlib.sha256(body).hexdigest()


def read_csv(body):
    reader = csv.DictReader(io.StringIO(body.decode('utf-8')))
    check(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), 'Duplicate headings')
    for row in reader:
        check(None not in row and None not in row.values(), 'Incomplete CSV row')
        yield row


def subset(row, columns):
    def value(text):
        if not text:
            return None
        if re.fullmatch(r'[+-]?\d+', text):
            return int(text)
        try:
            x = float(text)
        except ValueError:
            return text
        check(math.isfinite(x), 'Non-finite table entry')
        return x
    return {name: value(row[name]) for name in columns}


def number(text):
    value = float(text)
    check(math.isfinite(value), 'Non-finite trace sample')
    return value


def packed(row, scales):
    result = []
    for name, unit in scales.items():
        raw = number(row[name])
        integer = round(raw * unit)
        check(abs(integer) < 2**53 and (unit != 1 or raw == integer), f'Invalid {name}')
        result.append(integer)
    return result


def close(a, b, name):
    check(math.isclose(a, b, abs_tol=1.e-7, rel_tol=2.e-6), f'{name} disagrees with score table')


def make_key(c):
    if 'actual' not in c:
        return c['profile'] + '_' + c['label']
    key = f"g{c['actual']}_{c['label']}"
    if 'band' in c:
        key += '_b' + str(round(c['band'] * 1.e6))
    return key


def motion_index(doc):
    entries = {}
    for group in doc['groups']:
        q = group.get('record', group)
        hashes = doc['hashes'] if 'hashes' in doc else group['traces']
        for c in q['cases']:
            key = make_key(c)
            check(key not in entries, f'{key} duplicate input')
            entries[key] = c, hashes[key], q['table']
    return entries


def positions(key, body, case, columns, scores):
    """Take every tenth record and keep jumps, extremes and the neighborhood of faults."""
    check(case['stride'] == 1, key + ' needs single-period recording')
    rows = []
    for i, r in enumerate(read_csv(body)):
        check(list(r) == columns and number(r['frame']) == i + 1, key + ' wrong trace order')
        # Original motion has no distal load cell. The page hides these two fields.
        if 'measured' not in r:
            check('actual' not in case, key + ' missing load cell')
            r.update(measured='0', failed='-1')
        rows.append({k: number(v) for k, v in r.items()})
    n = len(rows)
    check(n == case['periods'] and n > 1, key + ' wrong duration')
    check([s['axis'] for s in scores] == ['A', 'B'], key + ' expected one score per axis')
    last = rows[-1]
    keep = {0, n - 1, *range(9, n, 10)}
    # Keep the original 50 us resolution around each drive change, failure,
    # first contact and injected fault. Never smooth a peak or move a trip.
    def around(i, count=20):
        keep.update(range(max(0, i-count), min(n, i+count+1)))

    if case['fault'] != 'ok' or case['bump']:
        around(case['event'])
    if case['bump']:
        around(case['event'] + 800)
    for i in range(1, n):
        if any(rows[i-1][k] != rows[i][k] for k in
               ('live', 'lease', 'valid', 'failed', 'a_flags', 'b_flags', 'a_off', 'b_off', 'hit')):
            around(i)
        for a in 'ab':
            if rows[i-1][a+'_limited'] != rows[i][a+'_limited']:
                around(i, 1)
    for k in MOTION:
        keep.add(min(range(n), key=lambda i: rows[i][k]))
        keep.add(max(range(n), key=lambda i: rows[i][k]))
    for a, score in zip('ab', scores, strict=True):
        for col, ref in [('output', 'end_rad'), ('dc', 'net_J'), ('regen', 'returned_J')]:
            close(last[a+'_'+col], score[ref], key + ' ' + col)
        close(max(r[a+'_phase'] for r in rows), score['winding_peak_A'], key + ' winding')
        if last[a+'_off'] >= 0:
            close(last[a+'_off'] / 36000., score['off_ms'], key + ' off time')
        else:
            check(score['off_ms'] is None, key + ' unexpected stop')
        close(last['frame']/20., score['duration_ms'], key + ' duration')
    close(last['contact_max'], scores[0]['contact_peak_Nm'], key + ' contact')
    check(all(0 <= r[a+'_'+k] <= 1800 for r in rows for a in 'ab' for k in 'uvz'), key + ' duty')
    return [packed(rows[i], MOTION) for i in sorted(keep)]


def check_series(series, scales, key):
    check(len(series) > 1, key + ' empty series')
    t = None
    for row in series:
        check(len(row) == len(scales) and all(type(v) is int and abs(v) < 2**53 for v in row),
              key + ' malformed sample')
        check(t is None or row[0] > t, key + ' sample time reversed')
        t = row[0]


def supply(rows, recorded):
    """Keep all published rail samples. These are decimated from the logic clock."""
    scores = {}
    for r in rows:
        if number(r['sample']):
            key = r['name']
            check(key not in scores, key + ' duplicate power result')
            scores[key] = subset(r, POWER_METRICS)
    trials = {k: dict(score=v, data=[]) for k, v in scores.items()}
    for r in recorded:
        key = r['case']
        trials[key]['data'].append(packed(r, POWER))
    for key, trial in trials.items():
        data = trial['data']
        check_series(data, POWER, key)
        score = trial['score']
        period = score['sample'] * 1000. / 36.
        check(-250000 <= data[0][0] <= -250000 + period + 30 and
              0 <= score['duration'] * 1000 - data[-1][0] <= period + 1 and
              all(abs(b[0] - a[0] - period) <= 2 for a, b in zip(data, data[1:])),
              key + ' missing rail data')
        after = [r[1]/POWER['V'] for r in data if r[0] >= 0]
        check(max(after) <= score['max_V'] + .0001 and min(after) >= score['min_V'] - .0001,
              key + ' out-of-bounds power trace')
        check(int(data[-1][list(POWER).index('grant')]) == score['grant'], key + ' grant')
    return trials


def build_data(cached=None):
    inputs = {}

    def source(path, expected=None):
        data = path.read_bytes()
        ident = sha(data)
        check(expected is None or expected == ident, f'Stale evidence or source {path.name}')
        inputs[path.relative_to(ROOT).as_posix()] = ident
        return data

    def require(mapping, root=HERE):
        for filename, wanted in mapping.items():
            p = (root / filename).resolve()
            check(p.is_relative_to(ROOT), 'Invalid source path')
            if inputs.get(p.relative_to(ROOT).as_posix()) != wanted:
                source(p, wanted)

    def manifest(name):
        item = json.loads(source(EVIDENCE / (name + '.json')))
        require(item.get('sources', {}))
        return item

    profiles = json.loads(source(ROOT / 'revb/profiles.json'))
    result = dict(version=1, revision=BASE, scales=dict(motion=MOTION, power=POWER),
                  motion={}, power={}, installation={})
    for study, (folder, table, names) in MOTIONS.items():
        doc = manifest(study)
        for group in doc['groups']:
            q = group.get('record', group)
            require(q['inputs'], ROOT)
            require({'joint.py': q['runner']})
            check(q['profiles'] == inputs['revb/profiles.json'], study + ' motor data changed')
        index = motion_index(doc)
        ref = doc.get('tables', {}).get(table.split('-')[-1])
        body = source(EVIDENCE / (table + '.csv'), ref)
        scores = list(read_csv(body))
        for key in names:
            c, want, columns = index[key]
            reference = [subset(r, MOTION_METRICS) for r in scores if r['trial'] == key]
            file = HERE / 'out' / folder / (key + '.csv')
            if cached is not None:
                data = cached['motion'][key]['data']
            else:
                check(file.exists(), f'Missing {file}, rerun the {study} experiment first')
                raw = file.read_bytes()
                check(sha(raw) == want, key + ' raw digest disagrees with original run')
                data = positions(key, raw, c, columns, reference)
            check_series(data, MOTION, key)
            check(data[0][0] == 1 and data[-1][0] == c['periods'], key + ' partial trace')
            p = profiles[c['profile']]
            check(key not in result['motion'], key + ' duplicate selection')
            result['motion'][key] = dict(source=study, digest=want, case=c, score=reference,
                ratio=c.get('actual', p['gear']), volts=c.get('voltage', p['bus']), data=data)

    doc = manifest('reject')
    require(doc['inputs'], ROOT)
    require({'reject.py': doc['python']})
    result['power'] = supply(read_csv(source(EVIDENCE / 'reject.csv')),
                             read_csv(source(EVIDENCE / 'reject-trace.csv')))
    for name, fields in INSTALL.items():
        study, kind = name.split('-')
        doc = manifest(study)
        require(doc.get('inputs', {}))
        rows = read_csv(source(EVIDENCE / (name + '.csv'), doc['tables'][kind]))
        result['installation'][kind] = [subset(r, fields) for r in rows]
    return result, inputs


def page(data):
    source = (VIEW / 'layout.html').read_text()
    for mark, value in (('STYLE', (VIEW / 'review.css').read_text()),
                        ('DATA', START + encode(data) + END),
                        ('CHARTS', (VIEW / 'charts.js').read_text()),
                        ('APP', (VIEW / 'review.js').read_text())):
        marker = '<!--' + mark + '-->'
        check(source.count(marker) == 1, 'Unexpected template marker ' + mark)
        source = source.replace(marker, value)
    return source


def readback(html):
    check(html.count(START) == 1, 'Expected one data block')
    raw, end, _ = html.partition(START)[2].partition(END)
    check(end != '', 'No data boundary')
    return json.loads(raw)


def report(data, inputs, text):
    manifest = dict(revision=BASE, inputs=inputs, renderer={}, clips={},
                    html_sha256=sha(text.encode()), data_sha256=sha(encode(data).encode()))
    for f in [Path(__file__), *(VIEW / k for k in ('layout.html','charts.js','review.js','review.css'))]:
        manifest['renderer'][f.relative_to(ROOT).as_posix()] = sha(f.read_bytes())
    for kind in ('motion', 'power'):
        manifest['clips'][kind] = {
            k: dict(samples=len(v['data']), sha256=sha(encode(v['data']).encode()),
                    source=v.get('digest', inputs['revc/evidence/reject-trace.csv']))
            for k, v in data[kind].items()
        }
    return json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2)+'\n'


def links(text, writing=False):
    for href in re.findall(r'href="([^"]*)"', text):
        ref = href.split('#')[0]
        variants = [ref.replace("'+clip.source+'", k) for k in MOTIONS] if "'+clip.source+'" in ref else [ref]
        for path in variants:
            p = (DEST.parent / path).resolve()
            if writing and p == MANIFEST:
                continue
            check(not path or (p.is_relative_to(ROOT) and p.is_file()), f'Broken review link {path}')


def verify(record=False, require_traces=False):
    fresh = record or require_traces
    data, sources = build_data(None if fresh else readback(DEST.read_text()))
    output = page(data)
    links(output, writing=record)
    check(readback(output) == data, 'Review data round trip')
    expected = report(data, sources, output)
    if record:
        DEST.write_text(output)
        MANIFEST.write_text(expected)
        links(output)
    check(MANIFEST.read_text() == expected and DEST.read_text() == output,
          'Review differs from checked inputs, regenerate with --record after investigating')
    if not fresh:
        print('SKIPPED original motion resampling. Use --require-traces after the experiments.')
    print('PASS', len(data['motion']), 'motion clips,', len(data['power']), 'rail clips,',
          sum(map(len, data['installation'].values())), 'installation rows,',
          len(sources), 'source bindings and exact page readback')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true', help='Rebuild the page from verified original CSVs')
    parser.add_argument('--require-traces', action='store_true', help='Also reproduce motion samples from original CSVs')
    verify(**vars(parser.parse_args()))
