"""Recordings -> one HTML file that needs nothing else. SPDX-License-Identifier: MIT"""
import base64
from pathlib import Path
from . import form
HERE = Path(__file__).resolve().parent; MARK = '<!--RECORDINGS-->'


def html(blobs):
    """blobs: the bytes of recording files. They go into the page unchanged."""
    if not blobs: raise ValueError('no recording')
    names = [form.loads(b)['name'] for b in blobs]
    if len(set(names)) < len(names): raise ValueError(f'two recordings have the same name: {names}')
    t = (HERE / 'page.html').read_text(); assert t.count(MARK) == 1
    return t.replace(MARK, '\n'.join(f'<script type="application/gzip" data-recording>{base64.b64encode(b).decode()}</script>' for b in blobs))


def write(files, out): out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html([Path(f).read_bytes() for f in files])); return out


def inside(text):
    """The recordings a page carries, for the test."""
    return [base64.b64decode(x.split('</script>')[0]) for x in text.split('data-recording>')[1:]]
