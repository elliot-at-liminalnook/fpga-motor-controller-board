"""MacroFab quote from specifications: board settings only; no login, no upload, no order."""
import time, re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
def click_text(t, last=True):
    e = [x for x in d.find_elements(By.XPATH, f"//*[normalize-space(text())='{t}']") if x.is_displayed()]
    if not e: return False
    d.execute_script("arguments[0].click()", e[-1 if last else 0]); time.sleep(3); return True
def price():
    t = d.execute_script("return document.body.innerText"); i = t.find("PCB Price"); return t[i:i+30].replace("\n", " ")
try:
    d.get("https://factory.macrofab.com/quick_quote"); time.sleep(12)
    print(click_text("Quote from Specifications")); time.sleep(6); print(click_text("Quote From Specifications")); time.sleep(12)
    print(d.current_url)
    print("mm", click_text("mm"))
    ins = [x for x in d.find_elements(By.CSS_SELECTOR, "input[type=text]") if x.is_displayed()][:2]
    for e, v in zip(ins, ("180", "150")): e.click(); e.send_keys(Keys.CONTROL, "a"); e.send_keys(v)
    print("update", click_text("Update")); time.sleep(4); print(price())
    lb = d.find_element(By.CSS_SELECTOR, "[data-testid=select_option_layer_count]"); lb.click(); time.sleep(1)
    opt = [x for x in lb.find_elements(By.CSS_SELECTOR, "[role=option]") if x.text.strip() == "4"][0]; opt.click(); time.sleep(5)
    print("4 layers:", price())
    print("2 oz", click_text("2 oz")); time.sleep(4); print("2 oz:", price())
    print("1 oz", click_text("1 oz")); time.sleep(4); print("1 oz:", price())
    print("TAB", click_text("Design Rules", last=False)); time.sleep(5)
    print("ext", click_text("Extended/Extended Drill")); time.sleep(3)
    print("save", click_text("Save")); time.sleep(6); print("extended both:", price())
    def panel():
        t = d.execute_script("return document.body.innerText"); a = t.find("PRICE & LEAD TIME"); b = t.find("PCB View")
        return t[a:b].replace("\n", " / ")
    q = d.execute_script("return [...document.querySelectorAll('input')].filter(e=>e.offsetParent!==null).map(e=>[e.type,e.value,e.name,e.placeholder])")
    print("inputs:", q)
    print("PANEL qty default:", panel())
    plus = [x for x in d.find_elements(By.XPATH, "//*[normalize-space(text())='+']") if x.is_displayed()]
    for k in range(4):
        d.execute_script("arguments[0].click()", plus[0]); time.sleep(4)
        print("after +%d:" % (k + 1), panel())
    print("asm tab", click_text("PCB + Assembly")); time.sleep(6); print("ASM:", panel())
    t = d.execute_script("return document.body.innerText"); open("pages/mf_asm.txt", "w").write(t)
finally:
    try: d.quit()
    except Exception: pass
