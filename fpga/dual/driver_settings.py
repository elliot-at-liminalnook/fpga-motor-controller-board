"""Guard assumptions shared by the heat, edge, trip and bring-up calculations."""
from pathlib import Path
import re

RTL = Path(__file__).resolve().parent / "rtl"


def read_words(rtl=RTL):
    def source(name):
        return re.sub(r"//.*", "", (rtl / (name + ".v")).read_text())
    core = source("channel_core")
    top = source("dual_top")
    if not all(x in core for x in ("drv8353_cfg cfg", ".cs_n(cs_drv_n)", "drv_ok && adc_ready", ".go(drv_go)")):
        raise ValueError("Cannot trace gate driver programming and readback through channel_core")
    if ".cs_drv_n(cs_drv_n[n])" not in top or "assign cs_drv_n" in top:
        raise ValueError("Check both channels' driver selects in dual_top")
    cfg = source("drv8353_cfg")
    words = tuple(int(re.search(rf"W{i}\s*=\s*11'h([\da-fA-F]+)", cfg)[1], 16) for i in range(2, 7))
    if words != (0x400, 0x343, 0x243, 0x329, 0x2a3):
        raise ValueError(f"Recalculate heat and limits for new DRV8353 words {words}")
    return words
