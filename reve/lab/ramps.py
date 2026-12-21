"""Independently price a proposed relaxation of the old current monitor.

Use *only* saved C traces and the documented transfer function. The saved
compatibility tables are read after calculation, never as inputs to the fit.
"""
import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
import numpy as np

from .records import ROOT, EVIDENCE, check, compare, receipt, csv_text

DATA = ROOT/'revc/evidence'
STUDIES = ('routed-arm', 'approach', 'progress')
TICKS = 20
CAP = 9830
SPAN = {'H': 80, 'arm': 40}


def amp(code, axis):
    return code * SPAN[axis]/13107.2


def code(ua, axis):
    # Reproduce rounding to float after each operation on the reporting CPU.
    f = np.float32
    scale = f(8)/(f(SPAN[axis]/(1638.4*6))*f(6))
    level = f(ua)*f(1e-6)*scale
    value = int(level + f(-0.5 if level < 0 else 0.5))
    check(abs(value) <= CAP and abs(amp(value, axis)*1.e6-ua) <= amp(.505, axis)*1.e6,
          'report outside decimal and binary rounding allowance')
    return value


@dataclass(frozen=True)
class Fit:
    tolerance: int
    start: int
    end: int


def minimum(a, b, boundary=False, cap=CAP):
    """Best achievable peak report error over adjacent half-ms holds.

    For each allowed slope, compute the range of required starting values.
    A constant is at least as good as any ramp going the opposite way.
    Endpoint limits are enforced. Arbitrary prior and next requests, with
    perfect foresight, are an optimistic relaxation of a causal checker.
    """
    check(isinstance(cap, int) and 0 < cap <= 13107 and max(abs(a), abs(b)) <= cap,
          'invalid report or cap')
    direction = 1 if b >= a else -1
    a, b = direction*a, direction*b
    d = np.arange(2*cap+1, dtype=np.int32)
    def drop(j):
        return (j*d+10)//20
    # Center jump uses 0..9 and 10..19. At an epoch boundary use 10..19
    # and the shared end at 20. The next ramp can stay constant there.
    k = 20 if boundary else 10
    bottom = np.minimum(a-drop(k-1), b-drop(min(20, k+9)))
    top = np.maximum(a-drop(k-10), b-drop(k))
    # For slope d the legal starting interval is [-cap,cap-d]. Its
    # intersection with [top-E,bottom+E] must contain an integer.
    error = np.maximum.reduce(((top-bottom+1)//2, top-(cap-d), -cap-bottom))
    slope = int(error.argmin())
    limit = int(error[slope])
    start = max(int(top[slope])-limit, -cap)
    return Fit(limit, direction*start, direction*(start+slope))


def unit_band(a, b):
    """Can the old rule accept a full ms? Check every potentially valid start."""
    # Consecutive outputs of those slopes differ by at most one. The
    # combined report bands add two more.
    if abs(a-b) > 3:
        return False
    # |prediction[9]-prediction[0]| <= 2 means |d| < 2.5*20/9.
    for d in range(-5, 6):
        shift = 1 if d > 0 else -1
        for start in range(a-1, a+2):
            if max(abs(start), abs(start+d)) > CAP:
                continue
            if all(abs(start+shift*((abs(d)*j+10)//20)-(a if j < 10 else b)) <= 1
                   for j in range(20)):
                return True
    return False

def read(study):
    recordings = defaultdict(dict)
    with (DATA/(study+'-traces.csv')).open() as f:
        for row in csv.DictReader(f):
            # The trace stamps the end of each captured 50 us frame.
            frame = float(row['ms'])*20 - 1
            k = round(frame)
            values = recordings[row['case']]
            check(k >= 0 and abs(k-frame) < 1.e-7 and k not in values, 'inconsistent time')
            values[k] = row
    for key, samples in recordings.items():
        check(not set(range(0, max(samples)+1, 5)).difference(samples), 'missing sample')
        latches = {int(r['latch']) for r in samples.values()} - {-1}
        check(len(latches) <= 1, 'multiple retreat starts')
        latch = next(iter(latches), -1)
        check(all(int(r['latch']) == (latch if k >= latch else -1)
                  for k, r in samples.items()), 'latch changed')
        for axis in SPAN:
            ua = []
            last = -1
            for k in sorted(samples):
                row = samples[k]
                if float(row[axis+'_active']) == 0:
                    continue
                value = float(row[axis+'_request_uA'])
                check(value.is_integer() and k//10 <= len(ua), 'integer or missing request')
                if k%10 == 0:
                    check(k//10 == len(ua), 'resume inside existing plan')
                    ua.append(int(value))
                check(len(ua) == 1+k//10 and ua[-1] == value, 'changed before local update')
                last = k
            yield key, axis, ua, (last+1)//TICKS, latch


def audit(record=False):
    cases, events = {}, {}
    total = inconsistent = 0
    inputs = [__file__]
    for study in STUDIES:
        inputs.append(DATA/(study+'-traces.csv'))
        for key, axis, seq, n, latch in read(study):
            codes = [code(x, axis) for x in seq]
            bad = sum(not unit_band(codes[j], codes[j+1]) for j in range(0, 2*n, 2))
            k = (study, key, axis)
            check(k not in cases, 'duplicate trace key')
            cases[k] = (n, bad)
            total += n
            inconsistent += bad
            if latch < 0:
                continue
            i, subframe = divmod(latch, 10)
            check(subframe == 0 and 0 < i < 2*n, 'unsupported retreat timestamp')
            a, b = codes[i-1:i+1]
            fit = minimum(a, b, i%2 == 0)
            events[k] = dict(study=study, case=key, axis=axis, trigger_us=latch*50,
                             previous_code=a, new_code=b, start=fit.start, end=fit.end,
                             tolerance=fit.tolerance,
                             error_A=round(amp(fit.tolerance, axis), 8))
    # Compare only after the independent readback.
    for kind, computed in [('cases', cases), ('events', events)]:
        path = DATA/('command-fit-'+kind+'.csv')
        inputs.append(path)
        with path.open() as f:
            expected = list(csv.DictReader(f))
        keys = [(r['study'], r['case'], r['axis']) for r in expected]
        check(len(set(keys)) == len(keys) and set(keys) == computed.keys(), 'case mismatch')
        for k, old in zip(keys, expected):
            if kind == 'cases':
                check(computed[k] == (int(old['full_ms']), int(old['incompatible_ms'])),
                      (k, computed[k], old))
            else:
                check(all(computed[k][col] == int(old[col]) for col in
                          ('trigger_us', 'previous_code', 'new_code')), (k, computed[k], old))
    table = EVIDENCE/'ramp-errors.csv'
    summary = dict(algorithm='20 samples per ms, two 500 us holds, endpoint limit 9830',
                   traces=len(cases), intervals_ms=total, rejected_ms=inconsistent,
                   numpy=np.__version__, changes=len(events))
    for axis in SPAN:
        values = [e['error_A'] for e in events.values() if e['axis'] == axis]
        summary[axis] = dict(min_A=min(values), median_A=float(np.median(values)),
                             max_A=max(values), one_code_A=amp(1, axis))
    check((total, inconsistent, len(events)) == (22626, 20849, 46), 'comparison moved')
    compare(table, csv_text(list(events.values())), record)
    receipt('ramps', inputs, summary, record, [table])
    print(summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true')
    audit(parser.parse_args().record)
