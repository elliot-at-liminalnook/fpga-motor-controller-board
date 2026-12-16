"""Exercise the offline force report with Chromium in a disposable profile."""
import argparse
from html import unescape
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from . import report,OUT
from ..held import need,digest

# File origins are isolated in Chromium. Only the child we just created
# can report its result. The frame avoids a browser minimum window width.
SHELL="""<!doctype html><html><head><meta charset="utf-8">
<style>body{margin:0;overflow:hidden}iframe{border:none;display:block}</style>
</head><body><output hidden id="result"></output>
<script>
addEventListener("message",e=>{
  if(e.source===document.querySelector("iframe").contentWindow)
    document.getElementById("result").textContent=JSON.stringify(e.data);
});
</script>
<iframe src="page.html%ROUTE%" width="%WIDTH%" height="%HEIGHT%"></iframe></body></html>"""
POST="""<script>
addEventListener("load",()=>{
  const err=document.getElementById("failure");
  const d=document.documentElement;
  const view={ok:document.body.dataset.ready==="true",width:innerWidth,height:innerHeight,
    theme:matchMedia("(prefers-color-scheme:dark)").matches,
    overflow:d.scrollWidth-d.clientWidth,
    problem:err.hidden?"":err.textContent,report:document.body.dataset.check||"",
    name:document.getElementById("expTitle").textContent};
  parent.postMessage(view,"*");
});
</script>"""


def probe(width=1280,height=960,route="",dark=False,test=True,capture=None,engine="chromium",full=True):
    exe=shutil.which(engine)
    need(exe,"Chromium unavailable. Browser checks skipped.")
    need(300<=width<=4000 and 400<=height<=6000 and re.fullmatch("[a-zA-Z0-9_/-]*",route),
         "invalid viewport or section")
    meta=json.loads(report.RECEIPT.read_text())
    need(digest(report.PAGE)==meta["page"],"rebuild before testing")
    with tempfile.TemporaryDirectory(prefix="pressure-view-") as work:
        folder=Path(work)
        page=report.PAGE.read_text()
        if test:
            sample=report.rows("projection")
            script=(report.UI/"test.js").read_text().replace("__STATIC_DATA__",report.compact(sample))
            script=script.replace("__ALL_PACKETS__",json.dumps(full))
            need(page.count("// LOCAL_BROWSER_CHECKS")==1,"browser insertion point")
            page=page.replace("// LOCAL_BROWSER_CHECKS",script)
        (folder/"page.html").write_text(page.replace("</body>",POST+"</body>"))
        start=folder/"local.html"
        start.write_text(SHELL.replace("%WIDTH%",str(width)).replace("%HEIGHT%",str(height))
             .replace("%ROUTE%","#"+route if route else ""))
        argv=[exe,"--headless","--no-first-run","--no-default-browser-check",
          "--disable-background-networking","--disable-sync","--disable-component-update",
          "--disable-extensions","--disable-gpu","--disable-crash-reporter",
          "--disable-features=Translate","--run-all-compositor-stages-before-draw",
          "--host-resolver-rules=MAP * ~NOTFOUND","--user-data-dir="+str(folder/"isolated"),
          "--force-device-scale-factor=1",f"--window-size={max(600,width)},{height}",
          "--hide-scrollbars","--dump-dom","--virtual-time-budget=3000"]
        if dark:argv.append("--force-dark-mode")
        if capture:
            capture.parent.mkdir(parents=True,exist_ok=True)
            argv.append("--screenshot="+str(capture.resolve()))
        run=subprocess.run(argv+[start.as_uri()],cwd=folder,timeout=120,capture_output=True,text=True)
        need(run.returncode==0,"headless browser failed "+run.stderr[-440:])
        raw=run.stdout.partition('id="result">')[2].partition("</output>")[0]
        need(bool(raw),"missing viewport response "+run.stdout[:240])
        detail=json.loads(unescape(raw))
        print(width,height,"dark" if dark else "light",route or "top",detail,flush=True)
        need(detail["ok"] and (width,height,dark)==(detail["width"],detail["height"],detail["theme"])
             and not detail["problem"] and detail["name"] and detail["overflow"]<=0,"rendering error")
        if test:need(detail["report"].startswith("PASS "),"interactive checks failed")
        if capture:need(capture.is_file() and capture.stat().st_size>6000,"missing image")
        return detail


def verify(engine="chromium"):
    for width,height,dark in ((1370,1030,False),(860,1000,True),(594,800,False),
                              (390,875,False),(320,780,True)):
        probe(width,height,dark=dark,engine=engine,full=width in (1370,320))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--browser",default="chromium")
    ap.add_argument("--preview",action="store_true")
    ap.add_argument("--width",default=1344,type=int)
    ap.add_argument("--height",default=1000,type=int)
    ap.add_argument("--dark",action="store_true")
    ap.add_argument("--route",default="")
    ap.add_argument("--test",action="store_true",help="exercise the selected viewport instead of the suite")
    options=ap.parse_args()
    if options.preview or options.test:
        label=(options.route or "opening").replace("/","-")+str(options.width)
        capture=OUT/"preview"/(label+("-dark" if options.dark else "")+".png") if options.preview else None
        probe(options.width,options.height,options.route,options.dark,options.test,capture,options.browser)
        if capture:print(capture)
    else:verify(options.browser)
