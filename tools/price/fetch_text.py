"""Open each URL in headless Firefox, wait, and save the visible text. Usage: fetch.py OUTDIR WAIT name=url ..."""
import sys, time, pathlib
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
out = pathlib.Path(sys.argv[1]); wait = float(sys.argv[2])
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
d.set_page_load_timeout(60)
try:
    for item in sys.argv[3:]:
        name, url = item.split("=", 1)
        try:
            d.get(url); time.sleep(wait)
            text = d.execute_script("return document.body ? document.body.innerText : ''")
            (out / f"{name}.txt").write_text(f"URL: {d.current_url}\nTITLE: {d.title}\n\n{text}")
            print(name, len(text), d.title[:80])
        except Exception as e:
            print(name, "ERROR", type(e).__name__, str(e)[:150])
finally:
    d.quit()
