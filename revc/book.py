"""Build the local engineering reader from the Revision C Markdown sources."""
import argparse
from collections import Counter
import html
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit

from .held import HERE,ROOT,EVIDENCE,canonical,data_hash,digest,need
from .baseline import save

DOCS=ROOT/'docs/rev-c'
VIEW=HERE/'book'
DEST=DOCS/'index.html'
META=EVIDENCE/'book.json'
E=html.escape
ASSETS=('page.html','style.css','reader.js','test.js','parts.svg')
PARTS={
    'Robot computer':'computer','Shared gateway':'gateway','Motor controller':'drive',
    'Hand':'grip','Force sensor':'sensor','Motion controller':'drive','Network link':'link',
    'Load support':'support','Battery supervisor':'battery','Branch monitor':'monitor',
    'Independent monitor':'monitor','Power switches':'bridge','Moving joint':'joint',
    'Energy sink':'sink','Power branch':'branch','Mechanical brakes':'support','Loaded arm':'joint',
    'Stop circuit':'stop','Operator':'operator'}

# Each source has one home. The cross-links retain the original chapter anchors.
CONTENTS=(
    ('Start here','DECISION SYSTEM GUIDE REVIEW SHORTLIST COVERAGE FINDINGS BOUNDARIES TRIALS CANDIDATES'),
    ('The moving arm','ROUTED-ARM OPERATING-AUDIT FLEX-ARM ARM-LOSS CUT-SCAN APPROACH PROGRESS CONTACT-STOP ARM-TRIAL ARM-TRIP ARM-CAPTURE ARM-WITNESS SHAFT-WORD LIMB-BUDGET BALANCE-ARM'),
    ('Cost and placement','INSTALLED-CHOICE ROBOT-BILL ROUTE-BUDGET FULL-OUTPUT ECONOMICS INSTALLED-POWER INSTALLED-SUPPORT SERVICE WORK-MIX CONTAINMENT WIRING'),
    ('Buying a controller','COMMERCIAL BUYER-INTERFACE BUYER-MOTION BUYER-RATES JUNCTION'),
    ('Protection and support','PERMISSION CURRENT TRIP-PAIR CLOCK WATCH REPEAT PULSE-CAPTURE PULSE-MONITOR PULSE-TIMING VOLTAGE-VETO FEED-STOP LOAD-PATH TRANSFER CATCH-PATH BRAKE-INTERFACE SUPPORT COAST-ROOM'),
    ('Source and braking','SOURCE-WINDOW RAIL-CHOICE RAIL-POWER DISTRIBUTION BUS-PULSES CUTOFF-ROOM REJECTION ISLAND ALLOCATION RESERVATIONS SHARING METER'),
    ('Switches and heating','STAGES TRANSISTOR SWITCH-MAP RINGING DAMPING GATES GATE-RANGE REFRESH HOT-PATH WINDING-CYCLE REPEAT-HEAT HEAT-MAP CONTACT-HEAT CYCLE-MEAN'),
    ('Precision and measurement','SAMPLE-TIME SAMPLE-WINDOW PRECISION ZERO-CODES ZERO SAMPLING TRIGGER EXTREMA STILL WITNESS NOISE FORCE MAGNETIC INLINE POSITION-GUARD ORIENTATION IDENTIFICATION TUNED BISS'),
    ('Motion and motors','MOTION RESPONSE SPEED-LIMIT GEARBOX HOLD-POSITION INTERACTION EFFORT ACTUATOR SATURATION ANTICIPATION ACCELERATION CORRECTION ROTATION ROTORS TURN-VOLTAGE LEAD CURVATURE DIRECTION RATE'),
    ('Controller implementation','PROCESSOR COMPUTE COMBINED COMBINED-PINS INTEGRATION BOUNDARY CLOSED CARRIER TIMERS COUNT-DRIVE PULSE-CARRY ARITHMETIC RECEIVERS'),
    ('Independent monitoring','AUTHORITY REFEREE SENTRY EDGE-CONTROL EDGE-COVERAGE WIDTH-REPORT REQUEST-REPORT CAPTURE BANKS ALIGNMENT JOINED'),
    ('Network and operations','REACTION COMMAND-FIT FLEET SYNCHRONY PACED COMMANDS TWO-COMMANDS INTENT BUS-TIMING RELOCK COMMISSION RECORDER REPLAY EXCHANGE'),
    ('Test methods and sources','PLANT DYNO PARTNER TIMESTEP INFLUENCE datasheet-log')
)
EXPR=re.compile(r'`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|(?<![\\\w*])\*([^*\n]+)\*(?!\*)|(<br>)')
ORDER=[k for _,keys in CONTENTS for k in keys.split()]


def slug(text):
    return re.sub(r'[^\w -]','',text.lower().strip()).replace(' ','-')


def target(label,raw):
    url=html.unescape(raw)
    external=urlsplit(url)
    if external.scheme:
        need(external.scheme=='https' and external.hostname,'Unsupported external reference')
        return E(url),' rel="noreferrer noopener"'
    need(not external.netloc and not external.query and not url.startswith('/'),'Nonlocal reference')
    dest=(DOCS/external.path).resolve()
    if not external.path:dest=DOCS/(label+'.md')
    need(dest.is_relative_to(ROOT),'Outside review folder '+url)
    if dest.parent==DOCS and dest.suffix=='.md':
        need(dest.stem in ORDER,'Missing chapter '+url)
        ref='#'+dest.stem.lower()
        if external.fragment:ref+='--'+external.fragment
        return E(ref),''
    need(dest in (DEST,META) or dest.is_file(),'Missing evidence '+url)
    return E(url),''


def inline(text,key):
    def safe(part):return E(part.replace('\\*','*'))
    out=[]
    pos=0
    for token in EXPR.finditer(text):
        code,name,url,bold,italic,br=token.groups()
        out.append(safe(text[pos:token.start()]))
        if code:out.append('<code>'+E(code)+'</code>')
        elif url:
            href,extra=target(key,url)
            out.append(f'<a href="{href}"{extra}>{inline(name,key)}</a>')
        elif bold:out.append('<strong>'+inline(bold,key)+'</strong>')
        elif italic:out.append('<em>'+inline(italic,key)+'</em>')
        elif br:out.append('<br>')
        pos=token.end()
    return ''.join(out)+safe(text[pos:])


def blocks(source,key):
    ls=source.splitlines()
    need(ls and ls[0].startswith('# ') and sum(x.startswith('# ') for x in ls)==1,'Chapter title '+key)
    i=1
    while i<len(ls):
        line=ls[i]
        i+=1
        if not line.strip():continue
        if line.startswith('```'):
            j=ls.index('```',i)
            yield '<pre tabindex="0"><code>'+E('\n'.join(ls[i:j]))+'</code></pre>'
            i=j+1
        elif line.startswith('#'):
            marks,title=line.split(' ',1)
            depth=len(marks)
            need(depth in (2,3),'Unexpected heading level')
            anchor=key.lower()+'--'+slug(title)
            yield f'<h{depth} id="{E(anchor)}">'+inline(title,key)+f'</h{depth}>'
        elif line.startswith('|'):
            start=i-1
            while i<len(ls) and ls[i].startswith('|'):i+=1
            rows=[t[1:-1].split('|') for t in ls[start:i]]
            need(len(rows)>=3 and len({len(v) for v in rows})==1 and
                 all(re.fullmatch(r'\s*:?-{2,}:?\s*',cell) for cell in rows[1]),'Table structure '+key)
            headers=''.join('<th scope="col">'+inline(v.strip(),key)+'</th>' for v in rows[0])
            yield '<div class="table" tabindex="0"><table><thead><tr>'+headers+'</tr></thead><tbody>'
            for row in rows[2:]:
                cells=['<th scope="row">'+inline(row[0].strip(),key)+'</th>']
                cells.extend('<td>'+inline(v.strip(),key)+'</td>' for v in row[1:])
                yield '<tr>'+''.join(cells)+'</tr>'
            yield '</tbody></table></div>'
        elif re.match(r'^(?:- |[0-9]+\. )',line):
            numbered=line[0].isdigit()
            tag='ol' if numbered else 'ul'
            pattern=r'^\d+\. ' if numbered else r'^- '
            start=i-1
            while i<len(ls) and re.match(pattern,ls[i]):i+=1
            offset=f' start="{int(line.split(".")[0])}"' if numbered else ''
            yield f'<{tag}{offset}>'
            for piece in ls[start:i]:yield '<li>'+inline(piece.split(' ',1)[1],key)+'</li>'
            yield '</'+tag+'>'
        else:
            yield '<p>'+inline(line,key)+'</p>'


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.refs=[]
        self.chapters=[]

    def handle_starttag(self,tag,attributes):
        fields=dict(attributes)
        need(not any(k.startswith('on') for k in fields),'Inline event attribute')
        if 'id' in fields:
            key=fields['id']
            need(key and key not in self.ids,'Repeated reader id '+key)
            self.ids.add(key)
        if tag=='a':
            self.refs.append(fields['href'])
        if tag=='use':
            need(fields['href'].startswith('#part-'),'Illustration reference')
            self.refs.append(fields['href'])
        if tag=='article':
            self.chapters.append(fields['id'])
        need(tag not in ('iframe','img','form','base','embed','object') and 'src' not in fields,
             'Unexpected embedded content')

    def finish(self):
        self.close()
        for name in self.refs:
            if name.startswith('#'):
                need(name[1:] in self.ids,'Unresolved jump '+name)
            else:target('DECISION',name)
        need(self.chapters==[k.lower() for k in ORDER],'Article coverage')


def sources():
    docs={p.stem:p for p in DOCS.glob('*.md')}
    need(len(ORDER)==len(set(ORDER)) and set(ORDER)==set(docs),'Reconcile chapters '+str(sorted(
        set(ORDER)^set(docs)))+' '+str([k for k,n in Counter(ORDER).items() if n!=1]))
    return docs


def system_story(pieces):
    # Draw the same three stages that appear in each source list. Map by
    # label so reordered scenarios cannot inherit the previous illustration.
    intro,*entries=''.join(pieces).split('<h2 ')
    need(len(entries)==8,'System examples')
    controls=['<div class="switcher"><label for="scenario">What happens?</label>',
              '<select id="scenario">']
    pages=[]
    seen=set()
    for item in entries:
        heading,rest=item.split('</h2>',1)
        name,title=heading.split('>',1)
        ref=name.split('"')[1]
        need(re.fullmatch('system--[a-z0-9-]+',ref) and ref not in seen,'Scenario anchor')
        seen.add(ref)
        controls.append(f'<option value="{ref}">{title}</option>')
        need(rest.count('<li>')==3 and rest.count('<ol start="1">')==1,'Three system stages')
        def icon(group):
            label=group[1]
            need(label in PARTS,'Unrecognized system role '+label)
            return ('<li><svg class="part" viewBox="0 0 100 74" aria-hidden="true">'
                    f'<use href="#part-{PARTS[label]}"/></svg><div><strong>{label}</strong>')
        diagram,hits=re.subn(r'<li><strong>([^<]+)</strong>',icon,rest)
        need(hits==3,'Missing illustrated role')
        diagram=diagram.replace('</li>','</div></li>')
        pages.append(f'<section class="example" aria-labelledby="{ref}"><h2 {heading}</h2>{diagram}</section>')
    controls.append('</select></div>')
    return [intro,*controls,'<div id="scenarios" aria-live="polite">',*pages,'</div>']


def assemble():
    docs=sources()
    nav,articles=[],[]
    for category,keys in CONTENTS:
        nav.append('<section><h2>'+E(category)+'</h2>')
        for key in keys.split():
            source=docs[key].read_text()
            title=source.splitlines()[0][2:]
            short=key.lower()
            nav.append(f'<a href="#{short}" data-slug="{short}">'+E(title)+'</a>')
            pieces=list(blocks(source,key))
            if key=='SYSTEM':pieces=system_story(pieces)
            articles.append(f'<article id="{short}" data-group="{E(category)}">'+
                f'<div class="folio"><span>{E(category)}</span><a href="{key}.md">Source text</a></div>'+
                f'<h1 tabindex="-1">{inline(title,key)}</h1>\n'+'\n'.join(pieces)+'</article>')
        nav.append('</section>')
    template=(VIEW/'page.html').read_text()
    fields={'PARTS':(VIEW/'parts.svg').read_text(),'STYLE':(VIEW/'style.css').read_text(),'READER':(VIEW/'reader.js').read_text(),
            'ARTICLES':'\n'.join(articles),'LIST':'\n'.join(nav),'COUNT':str(len(docs))}
    for name,v in fields.items():
        token='<!--'+name+'-->'
        need(template.count(token)==1 and '</script>' not in v,'Unsafe insertion or missing reader section')
        template=template.replace(token,v)
    audit=Audit()
    audit.feed(template)
    audit.finish()
    meta=dict(chapters=len(docs),links=len(audit.refs),sha256=data_hash(template.encode()),
              inputs={p.name:digest(p) for p in docs.values()},
              files={k:digest(VIEW/k) for k in ASSETS},script=digest(HERE/'book.py'),
              probe=digest(HERE/'book_probe.py'),launcher=digest(HERE/'view_probe.py'))
    return template,meta


def verify(record=False):
    content,meta=assemble()
    save(DEST,content,record)
    save(META,canonical(meta),record)
    print(meta['chapters'],'chapters and',meta['links'],'links in the offline reader')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
