"""Offline reading copy for the B planning documents' limited Markdown subset."""
import html
import re
from pathlib import Path
from os.path import relpath

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'board/rev-b/out'
FILES=['RESULT','RECOVERY','STORAGE','RETURNS','SHARED','CONTROL','BRIDGE','REBUILD','ARCHITECTURE','GUIDE','DECISIONS','STATUS','PRODUCT-VISION','REQUIREMENTS',
       'TORQUE','PRECISION','RESULTS','CORNERS','POWER','NETWORK','AIRTIME','COST',
       'AUDIT','VERIFICATION','REV-B-PLAN','ROADMAP','BASELINE']
def source(f):
    if f=='REBUILD':return ROOT/'revb/README.md'
    return next(folder/(f+'.md') for folder in (ROOT,ROOT/'revb',HERE) if (folder/(f+'.md')).is_file())
PAGES={source(f):f.lower() for f in FILES}
E=html.escape

def slug(text):
    return re.sub(r'[^\w -]','',text.lower().strip()).replace(' ','-')

def inline(s,p):
    def link(m):
        label,url=m.groups()
        url=html.unescape(url)
        if not url.startswith('https://'):
            name,_,anchor=url.partition('#')
            dest=(p.parent/name).resolve()
            if not dest.is_relative_to(ROOT):
                raise ValueError(url)
            if dest==HERE/'review.html':
                url='Compare.html'+('#'+anchor if anchor else '')
            elif dest in PAGES:
                url='#'+PAGES[dest]+('-'+anchor if anchor else '')
            else:
                url=relpath(dest,OUT)+('#'+anchor if anchor else '')
        return '<a href="'+E(url)+'">'+label+'</a>'
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,E(s))
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',s)

def chapter(p,key):
    lines=p.read_text().splitlines()
    yield '<article id="'+key+'"><div class="sub">ROBOTICS / REV B &nbsp; · &nbsp; '+E(key.upper())+'</div>'
    i=0
    while i<len(lines):
        line=lines[i]
        i+=1
        if not line.strip():continue
        if line.startswith('```'):
            j=lines.index('```',i)
            yield '<pre>'+E('\n'.join(lines[i:j]))+'</pre>'
            i=j+1
        elif line.startswith('#'):
            prefix,text=line.split(' ',1)
            n=str(len(prefix))
            yield '<h'+n+' id="'+key+'-'+slug(text)+'">'+inline(text,p)+'</h'+n+'>'
        elif line.startswith('|'):
            yield '<div class="table"><table>'
            tag='th'
            while True:
                if not re.match(r'^\|[ :|-]+$',line):
                    cols=line[1:-1].split('|')
                    yield '<tr>'+''.join(f'<{tag}>{inline(cell.strip(),p)}</{tag}>' for cell in cols)+'</tr>'
                    tag='td'
                if i>=len(lines) or not lines[i].startswith('|'):break
                line=lines[i]
                i+=1
            yield '</table></div>'
        elif re.match(r'^(- |\d+\. )',line):
            ordered=line[0].isdigit()
            tag='ol' if ordered else 'ul'
            yield '<'+tag+'>'
            while True:
                yield '<li>'+inline(line.split(' ',1)[1],p)+'</li>'
                if i>=len(lines) or not re.match(r'^(- |\d+\. )',lines[i]):break
                line=lines[i]
                i+=1
            yield '</'+tag+'>'
        else:
            yield '<p>'+inline(line,p)+'</p>'
    yield '<a class="up" href="#top">↑ Contents</a></article>'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    labels=['Engineering results','Power and protection','Diode and damping','Gate returns','Shared battery','Small currents','Switching study','Rebuild and verify','Who does what?','Terms explained','Five choices','Current status','Product vision',
            'Requirements','Torque and grip','Accuracy budget','Numerical results','Timing sensitivity',
            'Power and faults','Network and recording','CAN traffic','Costs','Rev A audit','Test plan',
            'Implementation plan','Roadmap','Reproduce A']
    def nav():
        return ''.join(f'<a href="#{k}">{label}</a>' for k,label in zip(PAGES.values(),labels,strict=True))
    out='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Robotics · Revision B design handbook</title><style>
*{box-sizing:border-box}html{scroll-padding-top:22px}body{margin:0;color:#17313a;background:#f9f9f4;font:17px/1.62 system-ui,sans-serif}
main{max-width:1310px;display:grid;grid-template-columns:245px minmax(0,1fr);margin:auto}
aside{background:#112f38;color:#e9f4ef;padding:24px;position:sticky;top:0;overflow:auto;height:100vh}
aside b{font-size:20px;line-height:1.25;display:block;margin-bottom:16px}
nav a,aside>a{color:#e1eeee;text-decoration:none;display:block;font-size:14px;padding:5px 2px}
nav a:hover,nav a:focus{background:#32565c}aside>a{border-block:1px solid #598086;color:#95eed3;margin:12px 0;padding:12px 0}
article{padding:38px 5%;border-bottom:2px solid #d3dfdb}h1,h2,h3{line-height:1.16;letter-spacing:-.025em;margin:1.5em 0 .55em}
h1{font-size:clamp(30px,4vw,49px);margin-top:.32em}h2{font-size:27px}h3{font-size:21px}p,li{max-width:78ch;overflow-wrap:anywhere}li{margin:.7em 0}ol,ul{padding-left:1.45em}
a{color:#056852;text-underline-offset:3px}.sub,.up{font:600 13px/1.5 monospace;letter-spacing:.05em;color:#146451}.up{display:block;margin-top:22px}
.table,pre{overflow:auto;margin:18px 0;background:white;border:1px solid #d6e2df;border-radius:8px}
pre{padding:20px;background:#e7f1ed;font:14px/1.55 monospace}code{background:#e5eeeb;border-radius:4px;padding:1px 4px;overflow-wrap:anywhere}
table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.5;font-variant-numeric:tabular-nums}th,td{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #e2e8e5;min-width:78px}
th{background:#e2eeeb}tr:last-child td{border:0}td:first-child{font-weight:600}section{min-width:0}
@media(max-width:780px){main{display:block}aside{height:auto;position:static;padding:18px}nav{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}article{padding:26px 5%}nav a{font-size:13px;padding:4px}td,th{min-width:116px}}
@media screen{section:has(:target) article:not(:target):not(:has(:target)){display:none}}
@media print{aside,.up{display:none}main{display:block}article{break-before:page}article:first-child{break-before:auto}body{font-size:11pt}tr{break-inside:avoid}table,pre{font-size:8pt}.table,pre{overflow:visible}td,th{padding:4px;min-width:0}}
</style></head><body id="top"><main><aside><b>Motor controller<br>Revision B</b>Owner review · On hold
<a href="Compare.html">Explore the tradeoffs →</a><nav>'''+nav()+'''</nav></aside><section>'''
    out+='\n'.join(s for p,k in PAGES.items() for s in chapter(p,k))
    out+='</section></main></body></html>'
    demo=(HERE/'review.html').read_text()
    for p,key in PAGES.items():
        demo=demo.replace('href="'+relpath(p,HERE)+'"', 'href="Handbook.html#'+key+'"')
    ids=re.findall(r' id="([^"]+)"',out)
    if len(ids)!=len(set(ids)):raise ValueError('duplicate heading')
    for a in re.findall(r'href="#([^"]+)"',out)+re.findall(r'href="Handbook.html#([^"]+)"',demo):
        if a not in ids:raise ValueError(a)
    demo_ids=re.findall(r' id="([^"]+)"',demo)
    if len(demo_ids)!=len(set(demo_ids)):raise ValueError('duplicate review identifier')
    for a in re.findall(r'href="#([^"]+)"',demo)+re.findall(r'href="Compare.html#([^"]+)"',out):
        if a not in demo_ids:raise ValueError(a)
    for a in re.findall(r'href="([^"]+)"',demo):
        if not a.startswith(('https://','#','Handbook.html#')):raise ValueError(a)
    for a in re.findall(r'href="([^"]+)"',out):
        if a.startswith(('https://','#','Compare.html')):continue
        if not (OUT/a.split('#')[0]).exists():raise ValueError(a)
    for name,text in [('Handbook.html',out),('Compare.html',demo)]:
        (OUT/name).write_text(text)
    print('Built',len(PAGES),'chapters in',OUT)

if __name__=='__main__':
    main()
