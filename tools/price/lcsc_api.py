"""Open LCSC, then POST JSON bodies to its own API from inside the page. Usage: lcsc_call.py OUTPREFIX 'path|json' ..."""
import sys, time, json, pathlib
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
d.set_script_timeout(60)
try:
    d.get("https://www.lcsc.com/category/1436.html"); time.sleep(10)
    for i, item in enumerate(sys.argv[2:]):
        path, body = item.split("|", 1)
        r = d.execute_async_script("""
          const cb=arguments[2];
          fetch('https://wmsc.lcsc.com/'+arguments[0],{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:arguments[1]})
            .then(r=>r.text()).then(t=>cb(t)).catch(e=>cb('ERR '+e));""", path, body)
        f = pathlib.Path(f"{sys.argv[1]}_{i}.json"); f.write_text(r); print(f, len(r), r[:200].replace("\n"," "))
        time.sleep(3)
finally:
    try: d.quit()
    except Exception: pass
