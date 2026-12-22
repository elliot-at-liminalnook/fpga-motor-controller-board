#!/usr/bin/env python3
"""Fetch the published design files and data sheets in sources.tsv and record hashes.

    ../../bin/light python3 -I fetch.py [id ...]
Raw bytes go to ../../data/raw/schematics (git-ignored). Everything fetched is data only.
"""
import datetime, hashlib, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / 'data/raw/schematics'
UA = 'Mozilla/5.0 (compatible; offline-literature-check/1.0)'


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    f = HERE / 'receipts.json'
    old = {r['id']: r for r in json.loads(f.read_text())} if f.exists() else {}
    rows = [l.rstrip('\n').split('\t') for l in open(HERE / 'sources.tsv') if l.strip() and l[0] != '#']
    for i, url, name, what, lic in rows:
        if (sys.argv[1:] and i not in sys.argv[1:]) or (not sys.argv[1:] and old.get(i, {}).get('sha256') and (RAW / name).exists()):
            continue
        p = RAW / name
        r = subprocess.run(['curl', '-sSL', '--compressed', '--max-time', '50', '--max-filesize', '60000000', '-A', UA,
                            '-o', str(p), '-w', '%{http_code}', url], capture_output=True, text=True)
        out = dict(id=i, url=url, file=name, what=what, licence=lic, status=r.stdout,
                   utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
        b = p.read_bytes() if p.exists() else b''
        good = r.stdout == '200' and not (name.endswith('.pdf') and b[:5] != b'%PDF-')
        if good:
            out.update(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
            if name.endswith('.pdf'):
                subprocess.run(['pdftotext', '-layout', str(p), str(p) + '.txt'], stderr=subprocess.DEVNULL)
        else:
            out.update(note=(r.stderr.strip() or 'not the expected file')[:200]); p.unlink(missing_ok=True)
        old[i] = out; print(i, r.stdout, out.get('bytes'), out.get('note', ''), flush=True)
        f.write_text(json.dumps([old[r[0]] for r in rows if r[0] in old], indent=1) + '\n')


if __name__ == '__main__':
    main()
