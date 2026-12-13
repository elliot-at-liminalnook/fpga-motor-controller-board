"""Cache maker PDFs only. No software install or executable content."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
CACHE = BASE.parents[1] / "docs/datasheets"
TEXT = BASE / "out/sheets"
TI = 'https://www.ti.com/lit/ds/symlink/'
DOC = BASE / 'datasheet-log.md'


def capture(*args):
    return subprocess.check_output(list(args), text=True).strip()


def ti(part):
    if not re.fullmatch(r'[a-z0-9-]+', part):
        raise ValueError(part)
    name = part + ".pdf"
    path = CACHE / "revb" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        tmp = TEXT / (name+'.part')
        url = capture('curl', '-fsSL', '--connect-timeout', '8', '--max-time', '40',
                      '--retry', '1', '--proto', '=https', '--proto-redir', '=https',
                      '-o', tmp, '-w', '%{url_effective}', TI+name)
        if urlsplit(url).hostname not in ['www.ti.com','ti.com'] or not tmp.read_bytes().startswith(b"%PDF-"):
            raise ValueError(f'Skipped {part}, invalid source or format')
        if not re.search(r"Pages:\s+[1-9]", capture("pdfinfo", tmp)):
            raise ValueError(f'Skipped {part}, missing pages')
        tmp.rename(path)
    extract(path)


def extract(path):
    txt = TEXT / (path.stem + ".txt")
    if not txt.exists() or path.stat().st_mtime > txt.stat().st_mtime:
        subprocess.run(['pdftotext','-layout',path,txt],check=True)


def register():
    header = '\n## TI downloads\n'
    source=DOC.read_text()
    # Later notes after the generated table belong to the reader.
    before,sep,body=source.partition(header)
    after=body.partition('\n## ')
    entries = [before.rstrip() + '\n'+header,
               'These are reference documents only. The register includes candidates examined and rejected. '
               'See the generated connection log for actual usage. Downloads on 2026-12-13 from TI over HTTPS. '
               'Hashes identify the local copies. They are not maker signatures.\n',
               '| Document | SHA-256 |', '| --- | --- |']
    for p in sorted((CACHE/'revb').glob('*.pdf')):
        if not p.read_bytes().startswith(b'%PDF-'):
            raise ValueError(p)
        entries.append(f'| [{p.stem}]({TI}{p.name}) | {sha256(p.read_bytes()).hexdigest()} |')
    DOC.write_text('\n'.join(entries)+'\n'+after[1]+after[2])


if __name__ == '__main__':
    TEXT.mkdir(parents=True, exist_ok=True)
    errors = []
    for arg in sys.argv[1:]:
        try:
            if arg.startswith('cached:'):
                extract(CACHE / (arg[7:] + ".pdf"))
            else:
                ti(arg)
        except (ValueError, subprocess.CalledProcessError) as exc:
            errors.append((arg,str(exc)))
    register()
    if errors:
        sys.exit(str(errors))
