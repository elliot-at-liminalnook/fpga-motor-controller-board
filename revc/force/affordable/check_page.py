"""Exercise the generated report with local headless Chromium, never a user profile."""
import subprocess, tempfile
from pathlib import Path
from .presentation import PAGE
from .learn import check

TEST = """
<script>
{
const set=(id,v)=>{el(id).value=v;el(id).dispatchEvent(new Event('input'))};
function expect(id,part){if(!el(id).innerText.includes(part))throw Error(id+' missing '+part)}
expect('score','Unresolved');
expect('tasks','Too few');
expect('money','$183.45');
set('station','dynamic');expect('money','$266.46');
set('hours','60');expect('minutes','60.0');
el('loose').click();expect('score','95.2%');
set('experiment','archive');expect('score','96.2%');
set('fault','backing');expect('stress','52 of 96');
set('cap','earlyStress');expect('stress','1 of 96');
set('method','nominal');expect('learn','9 of 96');
for(let mode of ['tight','mounted','wide']){
 set('spread',mode);expect('scale','Calibrated '+d.span[mode].personal[3].success);
}
for(let j of [1,64,85])for(let v of [0,1,2]){
 set('pair',j);set('view',v);set('time',350);
 if(el('plot').querySelectorAll('polyline').length!==[2,3,1][v])throw Error('missing line');
 if(el('plot').innerHTML.includes('NaN'))throw Error('plot');
}
document.body.dataset.verdict='checked';
}
</script>
"""


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"local.html"
        path.write_text(PAGE.read_text().replace("</html>",TEST+"</html>"))
        res=subprocess.run(["chromium","--headless","--disable-gpu","--disable-background-networking",
            "--disable-component-update","--no-first-run","--no-default-browser-check",
            "--host-resolver-rules=MAP * ~NOTFOUND","--user-data-dir="+tmp+"/isolated",
            "--dump-dom",path.as_uri()],capture_output=True,text=True,timeout=45)
        check(res.returncode==0 and 'data-verdict="checked"' in res.stdout,res.stderr[-1600:])
        print("Report controls and nine traces checked.")


if __name__=="__main__":
    verify()
