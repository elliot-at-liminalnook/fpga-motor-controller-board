"""Exercise navigation and fail closed on corrupt local evidence or markup."""
from html.parser import HTMLParser
import json
import unittest
from unittest.mock import patch

from revc import book as b
from revc.held import Mismatch


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words=[]

    def handle_data(self,text):
        self.words.extend(text.split())


class Reader(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(set(b.ORDER),{f.stem for f in b.DOCS.glob('*.md')})
        with patch.object(b,'ORDER',b.ORDER[:-1]),self.assertRaises(Mismatch):b.sources()
        with patch.object(b,'ORDER',b.ORDER+b.ORDER[:1]),self.assertRaises(Mismatch):b.sources()
        meta=json.loads(b.META.read_text())
        self.assertEqual(b.digest(b.DEST),meta['sha256'])
        self.assertEqual(meta['chapters'],len(b.ORDER))
        for key,path in b.sources().items():
            self.assertEqual(b.digest(path),meta['inputs'][key+'.md'])
        for key in b.ASSETS:
            self.assertEqual(b.digest(b.VIEW/key),meta['files'][key])

    def test_destinations(self):
        self.assertEqual(b.target('GUIDE','PROGRESS.md')[0],'#progress')
        self.assertEqual(b.target('GUIDE','#here')[0],'#guide--here')
        self.assertEqual(b.target('GUIDE','ARM-LOSS.md#reference')[0],'#arm-loss--reference')
        self.assertIn('noreferrer',b.target('GUIDE','https://example.org/a?b=1&c=2')[1])
        for invalid in ('absent.md','../missing.log','javascript:alert(1)','/etc/passwd','../../../outside',
                        'data:image/svg+xml,foo','http://example.com','//example.org/path'):
            with self.subTest(invalid=invalid),self.assertRaises(Mismatch):
                b.target('GUIDE',invalid)

    def test_markup(self):
        source="""# Trial
## The fault
| Signal | Cause |
|---|---|
| <sample> | Fault **active** |

1. Reset `a < b`
2. Check [the arm](ARM-LOSS.md) & output

```text
<invalid> & raw
```
"""
        rendered=''.join(b.blocks(source,'GUIDE'))
        text=Text()
        text.feed(rendered)
        self.assertEqual(' '.join(text.words),'The fault Signal Cause <sample> Fault active Reset a < b Check the arm & output <invalid> & raw')
        self.assertIn('href="#arm-loss"',rendered)
        self.assertIn('id="guide--the-fault"',rendered)
        self.assertIn('scope="row"',rendered)
        self.assertNotIn('<invalid>',rendered)
        for bad in (source[1:],source.replace('##','#'),source.replace('|---|---|','|---|'),
                    source.replace('| Signal |','| Signal | Extra |')):
            with self.assertRaises(Mismatch):list(b.blocks(bad,'GUIDE'))

    def test_scenario_bindings(self):
        source=b.sources()['SYSTEM'].read_text()
        panels=b.system_story(list(b.blocks(source,'SYSTEM')))
        self.assertEqual(''.join(panels).count('<use href="#part-'),24)
        for bad in (source.replace('**Hand**','**Missing object**'),source.replace('1. ','- '),
                    source.replace('## Restart after a fault','## Lift the arm')):
            with self.assertRaises(Mismatch):b.system_story(list(b.blocks(bad,'SYSTEM')))

    def test_reject_broken_edition(self):
        doc='<article id="test"><a href="#test">Test</a></article>'
        with patch.object(b,'ORDER',['TEST']):
            ok=b.Audit()
            ok.feed(doc)
            ok.finish()
            for broken in (doc+doc,doc.replace('#test','#missing'),doc+'<button onclick="go()">',
                           doc+'<iframe>',doc+'<img src="local">',doc+'<script src="file.js">',''):
                audit=b.Audit()
                with self.subTest(broken=broken),self.assertRaises(Mismatch):
                    audit.feed(broken)
                    audit.finish()
