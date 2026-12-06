"""Search LCSC for each MPN in a list file and save the page text. Usage: lcsc.py LIST OUTDIR"""
import sys, time, pathlib, urllib.parse
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
mpns = [l.split("|")[0].strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
out = pathlib.Path(sys.argv[2])
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
d.set_page_load_timeout(60)
try:
    for m in mpns:
        f = out / (m.replace("/", "_") + ".txt")
        if f.exists(): continue
        try:
            d.get("https://www.lcsc.com/search?q=" + urllib.parse.quote(m)); time.sleep(10)
            f.write_text(f"URL: {d.current_url}\nTITLE: {d.title}\n\n" + d.execute_script("return document.body.innerText"))
            print(m, "ok", flush=True)
        except Exception as e:
            print(m, "ERROR", type(e).__name__, flush=True)
finally:
    try: d.quit()
    except Exception: pass
