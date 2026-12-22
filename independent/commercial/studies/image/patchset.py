"""The merged moteus, for any choice of additions.  SPDX-License-Identifier: Apache-2.0

master.patch holds every change, marked by '#if MOTEUS_EXT_NAME' lines. `tree` applies it to vendor/moteus/fw and
resolves those lines, so that what is compiled holds no switches at all. The numbered files in patches/ are the
differences between such trees, one addition at a time: they, and not master.patch, are meant for reading.

  python3 -B studies/image/patchset.py --edit     # build/image/master/fw: the marked source, to edit
  python3 -B studies/image/patchset.py --write    # turn edits there into master.patch and patches/
"""
import difflib, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; WORK = BASE / 'build/image'; VENDOR = BASE / 'vendor/moteus/fw'
# In the order in which they build on one another. SUPERVISOR is last because it is the one to leave out if time is short.
ADDITIONS = {
    'WATCHDOG': 'Turn the motor off, then restart, when the control interrupt or the main loop stops',
    'COUNTER': 'Report how many control steps have been completed (register 0x1e0)',
    'REFLEX': 'Contact reflex and a torque permission which runs out by itself',
    'RECORDER': 'Keep 700 ms around a fault, at 1 kHz',
    'SYNC': 'Commands which take effect at a time on a shared clock',
    'DEADTIME': 'Correct the output voltage for switching dead time',
    'TORQUE': 'Torque table and friction correction',
    'SUPERVISOR': 'Compare the encoder and the current readings with the motor',
}
# LOWTRIP is in master.patch but not in the series: it changes a default, and that makes the drive throw away the
# whole saved group of gate driver settings (results/save.json). The trip level is a saved setting instead: settings/.
FULL = tuple(ADDITIONS); EXTRA = ('LOWTRIP',)
REG = {'COUNTER', 'REFLEX', 'RECORDER', 'SUPERVISOR', 'SYNC'}; POOL = set(FULL) - {'WATCHDOG', 'COUNTER'}


def resolve(text, on):
    """Keep the lines of the additions in `on`, drop the others and every marker."""
    known = set(on) | ({'REG'} if REG & set(on) else set()) | ({'MANY'} if len(POOL & set(on)) > 1 else set())
    out = []; stack = []; crossed = False   # (ours?, lines are kept)
    for line in text.splitlines(True):
        word = line.split()[0] if line.split() else ''
        keep = all(k for _, k in stack)
        if m := re.fullmatch(r'#if (!?)MOTEUS_EXT_(\w+)\n', line): stack.append((True, (m[2] in known) != bool(m[1]))); crossed = True; continue
        if word in ('#if', '#ifdef', '#ifndef'):
            assert 'MOTEUS_EXT' not in line, line
            stack.append((False, True))
        elif word == '#else' and stack[-1][0]: stack[-1] = (True, not stack[-1][1]); continue
        elif word == '#endif' and stack[-1][0]: stack.pop(); crossed = True; continue
        elif word == '#endif': stack.pop()
        if not keep or 'ext_features.h' in line: continue
        if crossed and not line.strip() and out and not out[-1].strip(): continue   # no two empty lines where something was left out
        out.append(line); crossed = False
    assert not stack
    return ''.join(out)


def read(root): return {str(p.relative_to(root)): p.read_text() for p in sorted(root.rglob('*')) if p.is_file() and 'emulator' not in p.parts and (p.suffix in ('.h', '.cc', '.ld') or p.name == 'BUILD')}


def master():
    """The marked source as {file: text}, from the vendor's files and master.patch."""
    tmp = WORK / 'from_patch'; shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(VENDOR, tmp / 'fw', symlinks=True)
    subprocess.run(['patch', '-p1', '--quiet', '-i', str(HERE / 'master.patch')], cwd=tmp, check=True)
    files = read(tmp / 'fw'); shutil.rmtree(tmp); return files


def tree(on, marked):
    files = {}
    for name, text in marked.items():
        header = re.fullmatch(r'ext_(\w+)\.h', name)
        if header and header[1].upper() not in on: continue
        if name == 'stm32g474.ld' and 'WATCHDOG' not in on: text = (VENDOR / name).read_text()
        if name == 'BUILD': text = ''.join(l for l in text.splitlines(True) if not (m := re.search(r'"ext_(\w+)\.h"', l)) or m[1].upper() in on)
        files[name] = resolve(text, on) if name.endswith(('.h', '.cc')) else text
    return files


def diff(a, b):
    out = []
    for name in sorted(set(a) | set(b)):
        x, y = a.get(name, ''), b.get(name, '')
        if x != y: out += difflib.unified_diff(x.splitlines(True), y.splitlines(True), f'a/fw/{name}' if name in a else '/dev/null', f'b/fw/{name}')
    return ''.join(out)


def series(marked):
    """(file name, text) of each numbered patch."""
    old = tree((), marked); out = []
    for i, (name, what) in enumerate(ADDITIONS.items(), 1):
        new = tree(FULL[:i], marked)
        out.append((f'{i:04}-{name.lower()}.patch', f'Subject: [PATCH {i}/{len(FULL)}] {what}\n\n{(HERE / "messages" / (name.lower() + ".txt")).read_text().strip()}\n\n'
                    'For moteus dfd74db (Apache-2.0). This change is offered under the same licence.\nWritten by an independent study, not by the maker. Never run on hardware.\n---\n' + diff(old, new)))
        old = new
    return out


def main():
    if sys.argv[1:] == ['--edit']:
        shutil.rmtree(WORK / 'master', ignore_errors=True)
        for name, text in master().items(): (p := WORK / 'master/fw' / name).parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    elif sys.argv[1:] == ['--write']:
        marked = read(WORK / 'master/fw'); assert tree((), marked) == read(VENDOR), diff(read(VENDOR), tree((), marked))
        (HERE / 'master.patch').write_text(diff(read(VENDOR), marked)); (HERE / 'patches').mkdir(exist_ok=True)
        for old in (HERE / 'patches').glob('*.patch'): old.unlink()
        for name, text in series(marked): (HERE / 'patches' / name).write_text(text)
    else: sys.exit(__doc__)


if __name__ == '__main__': main()
