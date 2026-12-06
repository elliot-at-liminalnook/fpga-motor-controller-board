"""PCBWay's public assembly estimate: enters part counts only; never uploads or adds to cart."""
import time, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
qty, unique, smd, bga, tht = sys.argv[1:6]
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
def fill_by_label(text, v):
    e = d.execute_script("""const t=arguments[0];return [...document.querySelectorAll('input[type=text]')].filter(e=>e.offsetParent!==null).find(e=>{let p=e;for(let k=0;k<4&&p;k++){p=p.parentElement;if(p&&p.innerText&&p.innerText.trim().length>3)break;}return p&&p.innerText.replace(/\\s+/g,' ').includes(t)})""", text)
    e.click(); e.send_keys(Keys.CONTROL, "a"); e.send_keys(v); e.send_keys(Keys.TAB); time.sleep(0.5)
try:
    d.get("https://www.pcbway.com/quotesmt.aspx"); time.sleep(12)
    for m in [x for x in d.find_elements(By.XPATH, "//*[normalize-space(text())='More']") if x.is_displayed()]:
        d.execute_script("arguments[0].click()", m); time.sleep(2)
    d.execute_script("arguments[0].click()", d.find_element(By.CSS_SELECTOR, "input[name=partVias][value='1']"))
    for n, v in (("hidICSensitive", "No"), ("hidICLocalIC", "No")):
        d.execute_script("arguments[0].click()", d.find_element(By.CSS_SELECTOR, f"input[name={n}][value='{v}']"))
    fill_by_label("Quantity", qty); fill_by_label("Unique Parts", unique); fill_by_label("SMD Parts", smd)
    fill_by_label("BGA/QFP Parts", bga); fill_by_label("Through-Hole", tht)
    pcb = d.find_element(By.ID, "chkPCB")
    if pcb.is_selected(): d.execute_script("arguments[0].click()", pcb)
    b = [x for x in d.find_elements(By.CSS_SELECTOR, "input[value='Calculate']") if x.is_displayed()][0]
    d.execute_script("arguments[0].click()", b); time.sleep(10)
    t = d.execute_script("return document.body.innerText")
    open(f"pages/pw_smt_{qty}.txt", "w").write(t)
    i = t.find("Detailed information"); print(t[i:i+200].replace("\n", " | "))
    for k in ("Assembly", "Total", "Shipping"):
        pass
    print(" | ".join(l for l in t.split("\n") if "$" in l and "Coupon" not in l and "extra" not in l)[:1500])
finally:
    try: d.quit()
    except Exception: pass
