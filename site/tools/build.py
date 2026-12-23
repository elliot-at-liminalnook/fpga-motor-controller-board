#!/usr/bin/env python3
"""Build the static site into public/. Artwork and data come from the earlier page's folder (SOURCE)."""
import base64,html,json,math,os,re,shutil,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent.parent; S=R/'src'; P=R/'public'
A=Path(os.environ.get('SOURCE','/home/elliot/Documents/Codex/2026-12-21/read-2/outputs/getairunning'))
REPO='https://github.com/elliot-at-liminalnook/fpga-motor-controller-board'
PUB=REPO+'/blob/11b8bc4099f9fd5e5dffc71d961a4a0332e54ee3/'
LATEST=REPO+'/blob/00001f2e5554a5958a831a0cc650fb84db0993b6/'  # Revisions D and E, pushed 2026-12-22.
for d in ('img','type','js','css','data'): (P/d).mkdir(parents=True,exist_ok=True)
def art():
    def hue(im,deg):
        a=im.split()[3]; h=np.asarray(im.convert('RGB').convert('HSV')).copy(); h[...,0]=(h[...,0].astype(int)+int(deg/360*255))%256
        o=Image.fromarray(h,'HSV').convert('RGB'); o.putalpha(a); return o
    full=Image.new('RGBA',(1200,1200))
    for f in ('base','left','load','right','bar'):
        im=hue(Image.open(A/f'static/art/hand-{f}-1592.webp').convert('RGBA'),205).resize((1200,1200),Image.LANCZOS); im.save(P/f'img/{f}.webp',quality=84,method=6); full.alpha_composite(im)
    full.save(R/'tools/hand.png')
    b=Image.open(A/'static/art/board-1630.webp').convert('RGBA'); b=b.crop(b.getbbox()); print('board',b.size); b.resize((1180,round(1180*b.height/b.width)),Image.LANCZOS).save(P/'img/board.webp',quality=82,method=6)
    for i in range(6):
        im=np.asarray(Image.open(A/f'static/art/layer-{i}.webp').convert('RGB')).astype(float); k=np.clip((im[...,0]-40)/190,0,1)[...,None]
        o=Image.fromarray((np.array([28,27,20])*(1-k)+np.array([255,205,0])*k).astype('uint8')); o.save(P/f'img/layer-{i}.webp',quality=70,method=6); o.resize((840,691),Image.LANCZOS).save(P/f'img/stack-{i}.webp',quality=62,method=6)
    for n,f in dict(head='CondensedExtraBold',text='Regular').items()|{('text-semi','SemiBold')}:
        subprocess.run([sys.executable,'-m','fontTools.subset',f'/usr/share/fonts/TTF/OpenSans-{f}.ttf','--unicodes=U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018-201D,U+2026,U+2212','--flavor=woff',f'--output-file={P}/type/{n}.woff'],check=True)
if '--fast' not in sys.argv: art()
lift=json.load(open(A/'static/data/lift.json')); F=[round((a+b)/2) for a,b in zip(lift['left'],lift['right'])]
ARM=json.load(open(S/'arm.json'))  # made by tools/arm.py
ART=json.load(open(S/'art.json'))  # rendered pictures and their positions, made by tools/art
j=lambda x:json.dumps(x,separators=(',',':'))
shutil.copy(S/'workbench.js',P/'js'); shutil.copy(S/'site.css',P/'css')
for f in ('parts.json','motors.csv','controller-results.zip','license.txt'): shutil.copy(A/'static/data'/f,P/'data')
CLIP='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="clip" viewBox="0 0 60 130"><path d="M52 34V96a22 22 0 0 1-44 0V26a17 17 0 0 1 34 0V90a11 11 0 0 1-22 0V40" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round"/></symbol></svg>'
def header(p):
    c=lambda n:' aria-current="page"' if p==n else ''
    return f'''<header><div class="strip">Research preview — all results so far come from computer simulations and calculations.</div><nav class="nav" aria-label="Main"><a class="logo" href="/"><svg aria-hidden="true"><use href="#clip"/></svg>Get AI Running</a><a href="/results.html"{c('results')}>Results</a><a href="/how-we-test.html"{c('how-we-test')}>How We Test</a><a class="wide" href="/workbench.html"{c('workbench')}>Workbench</a><a class="wide" href="/#who">Who We Are</a><a class="cta" href="/#ask">Tell Us What You Need</a></nav></header>'''
FOOT=f'''<footer><div class="in"><div><div class="big">Get AI Running</div><p>Research preview. Every result on this site comes from simulations and calculations and is subject to change. Nothing published here is safety-certified or ready to power or control real hardware.</p><p class="small">© 2026 Get AI Running LLC · Greensboro, NC · <a href="/data/license.txt">MIT License</a> · Typeface: Open Sans</p></div><nav aria-label="Footer"><a href="/results.html">Results</a><a href="/how-we-test.html">How We Test</a><a href="/workbench.html">Workbench</a><a href="/#who">Who We Are</a><a href="{REPO}">Code on GitHub</a><a href="/data/controller-results.zip" download>Download the data</a><a href="mailto:hello@getairunning.com">hello@getairunning.com</a></nav></div></footer>'''
def gram():
    d='M'+'L'.join(f'{(i-690)/(len(F)-690)*1200:.1f} {330-(F[i]/1000-458.9)*230:.1f}' for i in range(690,len(F)))
    return f'<svg viewBox="0 0 1200 400" role="img" aria-label="Grip force steps up from 459 to 460 grams and back"><path d="{d}" fill="none" stroke="#1238d6" stroke-width="9" stroke-linejoin="round"/><g transform="translate(478 48) rotate(90)" style="color:#1238d6"><use href="#clip" x="-30" y="-65" width="60" height="130"/></g><text x="1190" y="312" text-anchor="end" font-size="24">459 g</text><text x="1190" y="82" text-anchor="end" font-size="24">460 g</text></svg>'
def row(n,t,of=24): return '<div class="tally"><i aria-hidden="true">'+'<u class="y"></u>'*n+'<u></u>'*(of-n)+f'</i><p><b>{n} of {of}</b> {t}</p></div>'
def tally():
    return row(24,'hit the 1-gram step accurately')+row(19,'also held total grip force on target')
def armpose(armv,tip):
    """Where each rendered layer of the arm goes. home.js has the same sums."""
    P,K=ART['pose'],250/240*4; az,el=math.radians(P['az']),math.radians(P['el']); cx,cy=P['C']; ca,sa,cb,sb=math.cos(az),math.sin(az),math.cos(el),math.sin(el)
    A=np.array([[ca,0],[sa*sb,cb]]); scr=lambda x,y,d:A@[x-cx,y-cy]+[360+sa*d,cy-ca*sb*d]  # 360: the camera's centre lands mid-picture
    def solve(y): dx,dy=385,y-372; L=math.hypot(dx,dy); u=math.atan2(dy,dx)-math.acos((L*L+250**2-170**2)/(500*L)); e=(90+250*math.cos(u),372+250*math.sin(u)); return u,e,math.atan2(y-e[1],475-e[0])
    def turn(p0,p1,t,d): R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]); M=A@R@np.linalg.inv(A); q=scr(*p1,d)-M@scr(*p0,d); return 'matrix('+' '.join(f'{v:.4f}' for v in (M[0,0],M[1,0],M[0,1],M[1,1],*q))+')'
    y=352-armv*K; f=252-tip*K; u0,e0,v0=solve(P['wy']); u,e,v=solve(y); top=scr(475,62,-44)[1]
    return dict(up=turn((90,372),(90,372),u-u0,-9),fore=turn(e0,e,v-v0,-45),tool=f'translate(0 {(y-P["wy"])*cb:.2f})',face=f'translate(0 {(f-P["fy"])*cb:.2f})',obj=lambda ob:f'translate(0 {top*(1-ob):.2f}) scale(1 {ob:.4f})',spring=max(0,min(9,round((50-(y-34-f-16))/4))),A=A,scr=scr,E=e0,f=f)
def arm(name):
    # Finished picture for the recorded pair. home.js moves the same pieces, drawn at four times the arm's own movement.
    a,K,LB,B=ARM[name],250/240*4,355/7,ART['arm']; t=armpose(a['arm'][-1],a['tip'][-1]); p=a['force'][-1]/4.44822*LB; m=395-a['peak']/4.44822*LB; off=a['off']>=0; q=lambda x:f'id="{name}-{x}"'
    pic=lambda n:'<image href="/img/arm-%s.webp" x="%s" y="%s" width="%s" height="%s"/>'%(n,*B[n]); A=t['A']
    def lamp(x,y,d,r): c=t['scr'](x,y,d); return f'<circle class="lamp" transform="matrix({A[0,0]:.4f} {A[1,0]:.4f} 0 {A[1,1]:.4f} {c[0]:.2f} {c[1]:.2f})" r="{r}"/>'
    x,y,w,h=B['spring']; words='Motors off' if off else 'Motors on'
    return f'''<svg {q('svg')} class="armpic{' off' if off else ''}" viewBox="50 0 730 440" role="img" aria-label="{words} · {a['peak']/4.44822:.1f} lb peak force">
{pic('post')}<g {q('obj')} transform="{t['obj'](min(1,(t['f']-62)/127))}">{pic('obj')}</g><g class="robot">{pic('base')}</g>
<g {q('face')} transform="{t['face']}">{pic('face')}</g><g {q('tool')} class="robot" transform="{t['tool']}"><svg {q('spring')} x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{t['spring']*w:.2f} 0 {w} {h}"><image href="/img/arm-spring.webp" width="{w*10:.2f}" height="{h}" preserveAspectRatio="none"/></svg>{pic('tool')}</g>
<g {q('up')} class="robot" transform="{t['up']}">{pic('up')}{lamp(90,372,-33,20)}</g><g {q('fore')} class="robot" transform="{t['fore']}">{pic('fore')}{lamp(*t['E'],-67,16.5)}{lamp(475,ART['pose']['wy'],-65,13)}</g>
<text {q('state')} x="62" y="42" font-size="30">{'Motors off' if off else 'Motors on'}</text>
<rect x="710" y="40" width="40" height="355" rx="8" fill="#ffffff33"/><rect {q('bar')} x="710" y="{395-p:.1f}" width="40" height="{p:.1f}" rx="{min(8,p/2):.1f}" fill="#ffcd00"/>
<g {q('peak')} transform="translate(0 {m:.1f})"><path d="M700 0H760" stroke="#fff" stroke-width="6"/><text {q('num')} x="690" y="11" text-anchor="end" font-size="32" font-weight="600">{a['peak']/4.44822:.1f} lb</text></g>
<text x="730" y="430" text-anchor="middle" font-size="28">Force</text></svg>'''
def still(n):
    w,h=ART['stills'][n]; return f'<img src="/img/{n}.webp" width="{w}" height="{h}" alt="" loading="lazy">'
def spinner(k,i=''):
    m=ART['motors'][k]; return f'<div class="spin"{i} data-k="{k}" style="--r:{m["w"]/m["h"]:.4f}"><img src="/img/motor-{k}.webp" width="{m["w"]}" height="{m["h"]}" alt="" loading="lazy"></div>'
def cup(): return f'<div class="cup" style="--r:{ART["cup"]["w"]/ART["cup"]["h"]:.4f}">'+''.join(f'<img src="/img/cup-{n}.webp" id="cup-{n}" width="{ART["cup"]["w"]}" height="{ART["cup"]["h"]}" alt="" loading="lazy">' for n in ('base','left','load','right','bar'))+'</div>'
PATH=f'''<ol id="path" class="path">
<li><div class="pic">{still('bubble').replace('alt=""','alt="Pick up the cup"')}</div><div><h3>AI</h3><p>Plans the grasp and trajectory.</p></div></li>
<li class="us"><div class="pic"><img src="/img/board.webp" width="1180" height="818" alt="" loading="lazy"></div><div><h3>Motor controller</h3><p>Regulates current to each motor thousands of times a second. (Pictured: our Revision B design study, never built.)</p></div></li>
<li><div class="pic">{spinner('large',' id="rotor"')}</div><div><h3>Motor</h3><p>Converts electrical current into torque and motion.</p></div></li>
<li><div class="pic">{cup()}</div><div><h3>Hand</h3><p>Closes around the cup with controlled force.</p></div></li></ol>'''
# Five made-up motors from sim/16_identify/README.md (run of 2026-12-10): name, magnet pairs, picture, backward sensor, then measured/actual figures.
MOTORS=[('Medium drone motor',7,'medium',0,42.5,42.2,17.1,16,5.01,5),('Large drone motor',7,'large',1,28.1,28.2,21.9,22,4.99,5),('Wheel hub motor',15,'hub',0,204.2,203.2,507,500,2.51,2.5),('Flat robot-joint motor',21,'flat',0,103.6,103.2,61.2,60,4.02,4),('Small servo motor',4,'servo',1,355.8,353.2,886,900,2.52,2.5)]
def motorpick():
    m=MOTORS[0]; way=lambda b:'Backward' if b else 'Forward'
    rows=[('Electrical resistance',f'{m[4]} milliohms',f'{m[5]}'),('Inductance — governs how quickly current responds',f'{m[6]} microhenries',f'{m[7]}'),('Magnet pole pairs',m[1],m[1]),('Sensor direction',way(m[3]),way(m[3])),('Current delivered',f'{m[8]} amps',f'{m[9]} requested')]
    return '<div class="pick"><div class="who"><div class="rates" id="mpick" role="group" aria-label="Choose a simulated motor" hidden>'+''.join(f'<button class="pill" aria-pressed="{str(i==0).lower()}">{x[0]}</button>' for i,x in enumerate(MOTORS))+'</div><div class="stage">'+spinner(m[2],' id="mpic"')+'</div></div><table id="mtab"><caption>'+m[0]+'</caption><thead><tr><th scope="col">Property</th><th scope="col">Measured</th><th scope="col">Actual</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a,b,c in rows)+'</tbody></table></div>'
def simflow():
    I=[('Detailed circuit model','Simulates the exact switching behavior of transistors, traces, and motor windings.','Working now',still('circuit')),('Fast physics-based motor model','Distills that circuit behavior into a model fast enough for control testing.','Working now',spinner('medium')),
       ('Full robot simulation','Plugs the motor model into complete manipulation and movement tasks.','Planned',still('screen')),('Real robot validation','Measures physical hardware and feeds those measurements back to correct the models.','Planned',still('robot'))]
    return '<ol class="path flow">'+''.join(f'<li><div class="pic">{g}</div><div><h3>{t}</h3><p>{p}</p><p class="tag{" now" if s!="Planned" else ""}">{s}</p></div></li>' for t,p,s,g in I)+'</ol>'
def faults():
    k='fill="none" stroke="#14130e" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'; b=k.replace('#14130e','#1238d6').replace('width="5"','width="7"')
    pins=''.join(f'M{x} 22V8M{x} 98V112' for x in (62,80,98))+''.join(f'M42 {y}H28M118 {y}H132' for y in (42,60,78))
    I=[('The main chip freezes','A separate hardware watchdog circuit cuts power to both motors in about 0.14 ms (140 µs).',f'<rect x="42" y="22" width="76" height="76" rx="8" {k}/><path d="{pins}" {k}/><path d="M70 46V74M90 46V74" {b}/>'),
      ('A position sensor is wired backward','The controller detects the mismatch and shuts down that motor while the second motor continues running safely.',f'<circle cx="80" cy="60" r="20" {k}/><path d="M80 14A46 46 0 0 1 126 60M116 48L126 61L138 50" {k}/><path d="M80 106A46 46 0 0 0 126 60" {k} stroke-dasharray="1 11"/><path d="M80 14A46 46 0 0 0 34 60M22 50L34 61L44 48" {b}/>'),
      ('Two motor wires are swapped','The motor spins backward, and this revision didn’t notice. Takeaway: startup calibration needs an explicit direction check.',f'<circle cx="122" cy="60" r="32" {k}/><path d="M12 32H98" {k}/><path d="M12 60H34C56 60 56 88 78 88H100" {b}/><path d="M12 88H34C56 88 56 60 78 60H88" {b}/>'),
      ('Sensor readings arrive late','This revision didn’t detect stale data. Takeaway: the control loop needs to verify the age of every reading.',f'<circle cx="92" cy="60" r="42" {k}/><path d="M92 34V60L108 72" {b}/><path d="M10 40H34M4 60H30M10 80H34" {k}/>')]
    return '<div class="faults">'+''.join(f'<details><summary><svg viewBox="0 0 160 120" aria-hidden="true">{g}</svg><span>{t}</span></summary><p>{p}</p></details>' for t,p,g in I)+'</div>'
(P/'js/home.js').write_text((S/'home.js').read_text().replace('/*LIFT*/',j(dict(f=F,lg=lift['leftGap'],rg=lift['rightGap']))).replace('/*ARM*/',j(ARM)).replace('/*MOTORS*/',j(MOTORS)).replace('/*ART*/',j(dict(motors=ART['motors'],cup=ART['cup'],pose=ART['pose'],spring=ART['arm']['spring']))))
LAY=['Top','Layer 2','Layer 3','Layer 4','Layer 5','Bottom']
NEED=['Fine force control', 'Reliable shutdown', 'Works with my motor', 'Slip detection', 'Easy troubleshooting', 'Lower cost', 'Smaller or lighter', 'Open source', 'Something else']
def motors():
    m=json.load(open(A/'src/lib/motors.json'))['items']; r=lambda x,b:f'{x}:1' if x else ('Didn’t work direct-drive' if b else 'None tested worked')
    return ''.join(f'<tr><th scope="row">{i["name"]}</th><td data-l="Lowest working gear ratio">{r(i["ratios"][0],"Bot" in i["name"])}</td><td data-l="Under tougher conditions">{r(i["ratios"][1],"Bot" in i["name"])}</td></tr>' for i in m)
def results():
    W=dict(worked='Worked',mixed='Mixed',missed='Didn’t work'); o='';D=json.load(open(S/'results.json')); n=sum(len(g[2]) for g in D); c={k:sum(r[0]==k for g in D for r in g[2]) for k in W}
    demo={0:'demo-grip.html',1:'demo-arm.html'}
    for i,(t,q,rs) in enumerate(D):
        o+=f'<section class="grp"><h2>{t}</h2><p>{q}</p>{(S/demo[i]).read_text() if i in demo else ""}<div style="margin-top:22px">'
        for k,b,h,p,l,rev,path in rs:
            u=PUB if rev in 'BC' else LATEST; src=f'<a href="{u}{path}">Read the full test</a>' if u else 'Full write-up coming soon'
            o+=f'<article class="res" data-k="{k}"><div><div class="big">{b}</div><div class="st {k}">{W[k]}</div></div><div><h3>{h}</h3><p>{p}</p><p><b>Keep in mind:</b> {l}</p><p class="small">Revision {rev} · {src}</p></div></article>'
        o+='</div></section>'
    return f'''<main><section class="band ph"><div class="in"><h1>What worked, and what didn’t</h1><p class="lead">Here is the full ledger from our research so far: {c['worked']} results that worked, {c['mixed']} with mixed outcomes, and {c['missed']} that didn’t. Publishing only the wins hides where the real work is.</p><p class="lead"><b>Every result below comes from a simulation or calculation.</b> Revisions B through E track stages of the project, from earliest (B) to most recent (E).</p><div class="filt" role="group" aria-label="Show results" id="filt" hidden><button class="pill" data-f="" aria-pressed="true">All ({n})</button>'''+''.join(f'<button class="pill" data-f="{k}" aria-pressed="false">{W[k]} ({c[k]})</button>' for k in W)+f'''</div>{o}<div class="grp"><h2>See a way to solve one of these?</h2><p class="lead">Or need a capability that isn’t on this list yet? Let us know—every real-world requirement shapes what we test next.</p><p style="margin-top:24px"><a class="btn" href="/#ask">Tell us what you need</a></p></div></div></section></main>{FOOT}<script src="/js/home.js" defer></script><script>{{const f=document.getElementById('filt');f.hidden=false;f.onclick=e=>{{const b=e.target.closest('button');if(!b)return;for(const o of f.children)o.setAttribute('aria-pressed',o===b);for(const g of document.querySelectorAll('section.grp')){{let n=0;for(const r of g.querySelectorAll('.res')){{r.hidden=!!b.dataset.f&&r.dataset.k!==b.dataset.f;n+=!r.hidden}}g.hidden=!n}}}}}}</script>'''
def page(name,title,desc,body):
    url='https://getairunning.com/'+('' if name=='index' else name+'.html')
    v=dict(header=header(name),footer=FOOT,pub=PUB,latest=LATEST,repo=REPO,slip=row(3,"sliding objects were caught",22),gram=gram(),tally=tally(),path=PATH,motorpick=motorpick(),simflow=simflow(),faults=faults(),arm_before=arm('before'),arm_after=arm('after'),motors=motors(),layers=''.join(f'<img src="/img/stack-{i}.webp" alt="" loading="lazy" width="840" height="691">' for i in range(6)),
      layerbtns=''.join(f'<button class="pill" data-l="{i}" aria-pressed="{str(i==0).lower()}">{n}</button>' for i,n in enumerate(LAY)),chips=''.join(f'<label><input type="checkbox" name="need" value="{n}"><span>{n}</span></label>' for n in NEED))
    body=re.sub(r'\{\{(\w+)\}\}',lambda m:v[m[1]],body)
    body='<a class="skip" href="#main">Skip to main content</a>'+v['header']+body.replace('<main>','<main id="main">',1)
    icon="data:image/svg+xml,"+html.escape("%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23ffcd00'/%3E%3Cpath transform='translate(9.5 3) scale(.2)' d='M52 34V96a22 22 0 0 1-44 0V26a17 17 0 0 1 34 0V90a11 11 0 0 1-22 0V40' fill='none' stroke='%2314130e' stroke-width='9' stroke-linecap='round'/%3E%3C/svg%3E",quote=True)
    robots='<meta name="robots" content="noindex">' if name=='404' else f'<link rel="canonical" href="{url}">'
    (P/f'{name}.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{desc}">{robots}<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://getairunning.com/img/share.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#ffcd00"><link rel="icon" href="{icon}"><link rel="preload" href="/type/head.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="/css/site.css"></head><body>{CLIP}{body}</body></html>''')
page('index','Get AI Running — Open-source motor control for robots','Open-source hardware and software for the whole robot, starting with the motor controller. Research preview; all results are simulated.',(S/'index.html').read_text())
page('results','Results: what worked and what didn’t | Get AI Running','Every major finding from our open-source robot motor controller research—including mixed outcomes and failures. Simulated only.',results())
page('workbench','Workbench | Get AI Running','Inspect our Revision B six-layer motor controller board study, test automatic motor identification, and compare motor gearing for a heavy joint.',(S/'workbench.html').read_text())
page('how-we-test','How we test | Get AI Running','How we stress-test our open-source motor controller in simulation, where simulations break down, and how we’re working to close the gap to real hardware.',(S/'how-we-test.html').read_text())
page('404','Page not found | Get AI Running','This page doesn’t exist.','<main><section class="band ph"><div class="in"><h1>That page isn’t here.</h1><p class="lead">The site recently changed. It’s now about open source motor control for robots.</p><p style="margin-top:28px"><a class="btn" href="/">Go to the home page</a></p></div></section></main>{{footer}}')
(P/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: https://getairunning.com/sitemap.xml\n')
(P/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://getairunning.com/{x}</loc></url>' for x in ('','results.html','how-we-test.html','workbench.html'))+'</urlset>\n')
(P/'_redirects').write_text('/teams / 302\n')
shutil.copytree(R/'static',P,dirs_exist_ok=True)
for f in list(P.glob('*.html'))+[P/'sitemap.xml']:
    f.write_text(re.sub(r'(/(?:results|workbench|how-we-test))\.html',r'\1',f.read_text()))  # clean addresses, as Cloudflare serves them
print('built',sum(f.stat().st_size for f in P.rglob('*') if f.is_file())//1024,'KB total')
