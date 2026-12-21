"""Check every notebook mode in isolated headless Chromium. No network or user profile."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from . import presentation as P,study as T

TESTS="""
<script>
{
const check=(v,msg)=>{if(!v)throw Error(msg)}
const change=(id,x)=>{
  el(id).value=x
  check(val(id)!=='',id+' empty')
  el(id).dispatchEvent(new Event('input'))
}
const filled=(id,s)=>check(el(id).textContent.includes(s),id+' needs '+s)
check(document.body.dataset.ready==='yes','start')
for(let i=0;i<data.grid.length;++i){
  for(let v of ['physics','depth']) {
    change('inspection',v)
    change('stiff',i)
    change('size',i%2?24:48)
    let q=data.depth[data.grid[i]+' '+v]
    filled('buildCost',money(q.cost))
    filled('counts',integer(q.final.miss))
    check(el('hist').querySelectorAll('rect').length===6,'hist')
  }
}
for(let group of Object.keys(data.panels)) {
  change('panel',group)
  for(let k of Object.keys(data.panels[group])) {
    change('arm',k)
    for(let opt of el('outcome').options) {
      change('outcome',opt.value)
      check(el('jobs').querySelectorAll('.row').length===10,'jobs')
      filled('verdict',pct(data.panels[group][k].extended.mean))
    }
  }
}
for(let j=0;j<5;j++){
  change('case',j)
  for(let k of data.designs){
    change('actor',k)
    const row=data.traces[k][j]
    for(let s of Object.keys(series)){
      change('signal',s)
      change('time',-50)
      change('time',599)
      check(el('trace').querySelectorAll('polyline').length===(row.samples?series[s].length:0),'lines')
      if(row.samples)filled('readouts',row.samples.left[649].toFixed(2))
      check(!el('trace').innerHTML.includes('NaN'),'invalid value')
    }
  }
}
change('actor','chosen');change('case',0)
el('play').click();check(timer,'play')
el('play').click();check(!timer,'pause')
for(let opt of el('condition').options){
  change('condition',opt.value);filled('motion',integer(data.gravity[opt.value].fitted.ok))
}
change('offset',0);filled('lever','0.00 gf')
change('mass',5);change('offset',60);filled('lever','1.51 gf')
for(const scene of Object.keys(data.registration)){
  change('gesture',scene)
  for(const mode of Object.keys(data.registration[scene])){
    change('wiring',mode)
    for(const k of ['anchored','mirrored']){
      change('anchor',k)
      filled('identity',integer(data.registration[scene][mode][k])+' / 1,200')
      check(el('route').querySelectorAll('path').length===4,'missing wire')
    }
  }
}
for(const k of Object.keys(data.camera)){
  change('camera',k)
  filled('precision',integer(data.camera[k].final.good))
}
for(const k of ['refit','worn','novice']){
  change('serviceEnv',k)
  for(const part of Object.keys(data.repairs['default_'+k])){
    change('servicePart',part)
    filled('repair',String(data.repairs['default_'+k][part].repair.hands['48'].pass_all))
  }
}
for(let k of Object.keys(data.offers)){
  change('offer',k)
  filled('price',money(data.prices[k].installed))
}
change('offer','base');change('extra',1);filled('price','$150.04')
change('pay',0);filled('price','$120.07')
check(!/NaN|undefined|Infinity/.test(document.body.innerText),'missing values')
check(document.documentElement.scrollWidth<=innerWidth+1,'page overflow')
document.body.dataset.checked='yes'
}
</script>"""


def check(path,tests=TESTS,stem='review'):
    for size in ('1350,1050','412,900'):
        with TemporaryDirectory() as name:
            folder=Path(name)
            test=folder/'test.html'
            test.write_text(path.read_text().replace('<body>',"""<body><script>window.onerror=(m,u,line)=>{document.body.dataset.error=m+' at '+line}</script>""").replace('</body>',tests+'</body>'))
            args=['chromium','--headless','--disable-gpu','--disable-background-networking',
                '--disable-component-update','--disable-extensions','--disable-sync',
                '--no-first-run','--no-default-browser-check','--host-resolver-rules=MAP * ~NOTFOUND',
                '--user-data-dir='+str(folder/'isolated'),'--window-size='+size]
            r=subprocess.run(args+['--enable-logging=stderr','--dump-dom',test.as_uri()],
                    stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=54)
            T.require(r.returncode==0 and 'data-checked="yes"' in r.stdout and
                'Uncaught ' not in r.stderr, str(r.returncode)+r.stderr[-1400:]+r.stdout.partition('<body')[2][:300])
            print('Report controls passed at',size)
            dest=T.OUT/(stem+'-'+size.split(',')[0]+'.png')
            subprocess.run(args+['--screenshot='+str(dest),path.as_uri()],cwd=folder,timeout=40,
                           stderr=subprocess.DEVNULL,check=True)


if __name__=='__main__':
    check(P.DEST)
