"""Read JLCPCB's public bare-board quote for given settings. Enters only board settings; never saves to cart."""
import sys, time, re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
CHOOSE = r"""
const [label, option] = arguments;
const vis = e => e.offsetParent !== null;
const btns = [...document.querySelectorAll('button')].filter(b => vis(b) && b.innerText.trim() === option);
for (const b of btns) {
  const g = b.closest('.main-btn-group'); if (!g) continue;
  const l = g.querySelector('label'); if (!l || !l.innerText.trim().startsWith(label)) continue;
  b.click();
  return new Promise(r => setTimeout(() => r((b.className.includes('cur') ? 'selected' : 'clicked, not selected') + (b.disabled ? ' (disabled)' : '')), 1500));
}
return 'not found among ' + btns.length;
"""
o = Options(); o.add_argument("-headless")
d = webdriver.Firefox(options=o, service=Service("/snap/bin/geckodriver"))
def price():
    t = d.execute_script("return document.body.innerText")
    a = t.find("Charge Details"); b = t.find("SAVE TO CART")
    return re.sub(r"\n+", " | ", t[a:b])
try:
    d.get("https://cart.jlcpcb.com/quote"); time.sleep(12)
    for name, v in (("stencilLength", "180"), ("stencilWidth", "150")):
        e = d.find_element(By.NAME, name); e.send_keys(Keys.CONTROL, "a"); e.send_keys(v); e.send_keys(Keys.TAB)
    time.sleep(2)
    print("layers", d.execute_script("return (async () => {" + CHOOSE + "})()", "Layers", "4")); time.sleep(4)
    print("BASE 4 layer 180x150, qty 5:", price())
    for label, opt in [a.split("=") for a in sys.argv[1:]]:
        print(label, opt, d.execute_script("return (async () => {" + CHOOSE + "})()", label, opt)); time.sleep(4)
        print("  ->", price())
    t = d.execute_script("return document.body.innerText")
    i = t.find("PCB Qty"); print("QTY area:", t[i:i+60].replace("\n", " | "))
finally:
    try: d.quit()
    except Exception: pass
