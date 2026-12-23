#!/usr/bin/env python3
"""Takes one person's folder names out of the files of other studies. SPDX-License-Identifier: MIT

    python3 -B studies/fresh2/fix_paths.py                 says what it would change
    python3 -B studies/fresh2/fix_paths.py --write         changes it
    python3 -B studies/fresh2/fix_paths.py --write DIR     the same in another copy of independent/commercial

It finds the lines by pattern, so that this file does not publish the path that it removes. A second run changes nothing. It adds one small program,
bin/boost-include, which prints a folder that holds only the Boost headers, and lets the build scripts ask that."""
import re, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]; HOME = r'/home/[a-z]\w*'
HELPER = '''#!/usr/bin/env bash
# Prints a folder that holds only the Boost headers. SPDX-License-Identifier: MIT
# g++ breaks when /usr/include itself is given as an extra system folder, so this makes a link in build/inc.
set -euo pipefail
I="$(cd "$(dirname "$0")/.." && pwd)/build/inc"
for d in "${BOOST_INCLUDE:-}" /usr/include "$HOME/.local/opt/arch-build/usr/include"; do
  [ -n "$d" ] && [ -e "$d/boost/version.hpp" ] || continue
  r="$(cd "$d/boost" && pwd -P)"; mkdir -p "$I"
  [ "$(readlink -f "$I/boost" 2>/dev/null)" = "$r" ] || ln -sfn "$r" "$I/boost"
  echo "$I"; exit
done
echo "Boost headers not found. On Arch Linux: sudo pacman -S boost" >&2; exit 1
'''
SHELL = (r'BOOST="\$\{BOOST_INCLUDE:-' + HOME + r'/[^}"]*\}"', 'BOOST="$("$C/bin/boost-include")"')
ASK = "sp.run([TOP / 'bin/boost-include'], capture_output=True, text=True, check=True).stdout.strip()"
SCRIPT = (r'(?<="script": ")' + HOME + r'/[^"]*?/(?=independent/commercial/)', '')
# file -> (pattern, replacement)
FIX = {
    'adapters/moteus/build.sh': [SHELL], 'adapters/moteus/build_vendor_tests.sh': [SHELL], 'studies/quietfw/build.sh': [SHELL],
    'studies/commission/build.py': [("'" + HOME + r"/[^']*/usr/include'", ASK)],
    'studies/currentcheck/build.py': [("boost = '" + HOME + r"/[^']*'; text = \(a / 'build\.sh'\)\.read_text\(\); assert boost in text", "boost = " + ASK.replace('sp.run', 'subprocess.run').replace('TOP', 'BASE'))],
    'studies/benchday/build.py': [(r"re\.search\(r'BOOST_INCLUDE:-\([^\n]*?\.read_text\(\)\)\[1\]", ASK)],
    'joint/image/build.py': [(r"re\.search\(r'BOOST_INCLUDE:-\([^\n;]*?\.read_text\(\)\)\[1\]", ASK)],
    'tests/test_currentcheck.py': [(r"re\.search\(r'/\\S\*arch-build/usr/include', \(BASE / 'adapters/moteus/build\.sh'\)\.read_text\(\)\)\[0\]", ASK.replace('sp.run', 'subprocess.run').replace('TOP', 'BASE'))],
    'openstack/robot/README.md': [(r'(?m)^cd ' + HOME + r'/\S+\n', '# from the repository root\n')],
    'openstack/fast/equal.json': [SCRIPT], 'openstack/fast/equal/safety.json': [SCRIPT],
    'openstack/fast/equal.py': [(r'write_text\(json\.dumps\(out, indent=1\) \+ "\\n"\)', 'write_text(json.dumps(out, indent=1).replace(f"{HERE.parents[3]}/", "") + "\\n")')],        # or the next run writes the path back
    'studies/fresh/audit.json': [(HOME + r'/', '/home/NAME/')],
}


def fix(top, write=False):
    """-> [(file, state)], state one of 'to change', 'changed', 'clean', 'missing'."""
    out = []
    for f, rules in FIX.items():
        p = top / f
        if not p.exists(): out.append((f, 'missing')); continue
        t = new = p.read_text()
        for a, b in rules: new = re.sub(a, lambda m: b, new)
        if new != t and write: p.write_text(new)
        out.append((f, 'clean' if new == t else 'changed' if write else 'to change'))
    h = top / 'bin/boost-include'
    if not h.exists() or h.read_text() != HELPER:
        if write: h.write_text(HELPER); h.chmod(0o755)
        out.append(('bin/boost-include', 'changed' if write else 'to change'))
    return out


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--write']
    for f, s in fix(Path(a[0]) if a else TOP, '--write' in sys.argv): print(f'{s:10} {f}')
