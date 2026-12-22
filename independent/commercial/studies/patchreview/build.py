#!/usr/bin/env python3
"""Build moteus in the reviewed patch order. SPDX-License-Identifier: Apache-2.0

  PATCHREVIEW_WORK=/some/folder python3 -B studies/patchreview/build.py [first|motor|seventeen|health|oversample]

Development build: the method and the compiler flags of ../faultwire/build.py, in our own folder. Not the maker's official build.
`first`: what a loaded joint may get first. `motor`: everything that survives this review.
`health` and `oversample` exist only to show how settings are lost, `seventeen` that one settings group too many stops the start.
"""
import importlib.util, json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]
spec = importlib.util.spec_from_file_location('faultwire_build', BASE / 'studies/faultwire/build.py'); fb = importlib.util.module_from_spec(spec); spec.loader.exec_module(fb)
fb.WORK = pathlib.Path(os.environ.get('PATCHREVIEW_WORK') or BASE / 'build/patchreview')
IMAGE = {p.name[:4]: p for p in sorted((BASE / 'studies/image/patches').glob('*.patch'))}
WIRE = sorted((BASE / 'studies/faultwire/patches').glob('*.patch')); FIX = {p.name[:4]: p for p in sorted((HERE / 'patches').glob('*.patch'))}
# The order to apply. Each image is a list of files.
ORDER = {
    'first': [IMAGE['0001'], IMAGE['0002'], *WIRE, FIX['0101'], FIX['0104']],
    'motor': [IMAGE[k] for k in ('0001', '0002', '0003', '0004', '0005', '0006', '0007')] + WIRE + [FIX[k] for k in ('0101', '0102', '0103', '0104')],
    'seventeen': [*IMAGE.values(), *WIRE, HERE / 'planted/one-more-group.patch'],
    'health': [IMAGE['0001'], WIRE[0]],
    'oversample': [BASE / 'studies/quietfw/oversample.patch'],
}
fb.IMAGES = ORDER; fb.DOG = []  # ../image/patches/0001 brings its own header


def main():
    fb.WORK.mkdir(parents=True, exist_ok=True); f = HERE / 'results/build.json'; rep = json.loads(f.read_text()) if f.exists() else {}
    rep['command'] = 'python3 -B studies/patchreview/build.py'
    for n in sys.argv[1:] or ORDER:
        try: rep[n] = fb.build(n)
        except StopIteration: rep[n] = {'program': 'linked; it has no watchdog, so its address is not reported'}
        rep[n]['order'] = [str(p.relative_to(BASE)) for p in ORDER[n]]; print(n, json.dumps(rep[n]), flush=True)
    f.write_text(json.dumps(rep, indent=1) + '\n')


if __name__ == '__main__': main()
