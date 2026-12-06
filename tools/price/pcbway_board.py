"""Read PCBWay's public bare-board quote for this board. Enters only board settings; never adds to cart."""
import time, re, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
def pick(cls, data):
    e = d.find_element(By.CSS_SELECTOR, f"a.{cls}[data='{data}']"); d.execute_script("arguments[0].click()", e); time.sleep(1)
    return "active" in e.get_attribute("class")
def text_field(i, v):
    e = d.find_element(By.ID, i); d.execute_script("arguments[0].value=''", e); e.click(); e.send_keys(v); e.send_keys(Keys.TAB); time.sleep(1)
try:
    d.get("https://www.pcbway.com/orderonline.aspx"); time.sleep(12)
    text_field("hidLength", "180"); text_field("hidWidth", "150")
    d.find_element(By.ID, "hidNum").click(); time.sleep(1)
    d.execute_script("arguments[0].click()", d.find_element(By.CSS_SELECTOR, "input[name='countNumer'][value='5']"))
    time.sleep(2)
    print("qty value:", d.find_element(By.ID, "hidNum").get_attribute("value"))
    print("4 layers", pick("clshidLayers", "4"), "| 3/3mil", pick("clsLineWeight", sys.argv[1]), "| 0.2mm", pick("clsVias", "0.2"),
          "| ENIG", pick("clsPlatingType", "Immersion gold"))
    more = [x for x in d.find_elements(By.PARTIAL_LINK_TEXT, "Customized Services") if x.is_displayed()]
    if more: d.execute_script("arguments[0].click()", more[0]); time.sleep(2)
    t = d.execute_script("return document.body.innerText")
    i = t.find("Customized Services"); print("ADV:", t[i:i+1500].replace("\n", " | "))
    for cu in ("1 oz Cu", "2 oz Cu"):
        print(cu, pick("clsCopperThickness", cu))
        b = [x for x in d.find_elements(By.CSS_SELECTOR, "input[value='Calculate']") if x.is_displayed()][0]
        d.execute_script("arguments[0].click()", b); time.sleep(10)
        t = d.execute_script("return document.body.innerText")
        lines = [l for l in t.split("\n") if "$" in l or "day" in l.lower() or "Total" in l]
        print("  ", " | ".join(lines[:60]))
        open(f"pages/pcbway_{sys.argv[1].replace('/','-')}_{cu[0]}oz.txt", "w").write(t)
finally:
    try: d.quit()
    except Exception: pass
