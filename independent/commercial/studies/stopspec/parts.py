"""Every rating the stop board leans on: part, page, and words that must be on that page. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.parts     (from independent/commercial. Reads the stored data sheets, writes parts.tsv)

The data sheets are not in git. This records their hashes. If one is missing or a phrase is not on its page, it says so and exits 1.
"""
import hashlib, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; DS = ROOT.parents[1] / 'docs/datasheets'; RAW = ROOT / 'data/raw'
PARTS = [  # place on the board, part, rating used, file, document, page, words on the page
 ('U1 U3 U4 U5 timers', 'SN74LVC1G123', 'restarts on every edge. Pulse = factor x R x C, factor only as a typical curve', DS / 'sn74lvc1g123.pdf', 'TI SCES586E', 15, 'tw'),
 ('U6 receiver', 'SN74LVC1G17', '3 V: rises at 1.48 to 1.92 V, falls at 0.89 to 1.20 V', DS / 'sn74lvc1g17.pdf', 'TI SN74LVC1G17', 6, '1.92'),
 ('Q1 Q2 Q3 Q4', 'BSS138', '50 V, threshold 0.8 to 1.5 V', RAW / 'stopspec/bss138.pdf', 'onsemi BSS138', 2, 'Gate Threshold Voltage'),
 ('Q5 brake plus side', 'TPS1H200A-Q1', '4 to 40 V, so only on the 24 V rail. 2.5 A', RAW / 'architecture/ti-tps1h200/source.pdf', 'TI SLVSEE0E', 4, '42'),
 ('Q5 input', 'TPS1H200A-Q1', 'low below 0.8 V, high above 1.8 V, own pull-down', RAW / 'architecture/ti-tps1h200/source.pdf', 'TI SLVSEE0E', 6, '1.8'),
 ('Q6 brake minus side', 'DMN10H120SE', '100 V, 122 mohm at 6 V gate, threshold 1.5 to 3 V: drive it from 10 V, not 5 V', RAW / 'stopspec/dmn10h.pdf', 'Diodes DMN10H120SE', 2, 'Gate Threshold Voltage'),
 ('U8 gate for Q6, U10 gate for Q8', 'UCC27517', 'supply 4.5 to 18 V, input high above 2.4 V at most', RAW / 'architecture/ti-ucc27517/source.pdf', 'TI SLUSAY4D', 6, 'Input signal high'),
 ('D6 brake clamp', 'SMCJ58A', '64.4 to 71.2 V, 1500 W for 1 ms', DS / 'rescued-2026-12-10/smcj.pdf', 'Vishay SMCJ', 2, 'SMCJ58A'),
 ('brake coil', 'mayr ROBA-servostop size 80', '24 V opens it, 8 V holds it, 6.7 W', DS / 'revc/mayr-8981.pdf', 'mayr B.8981.EN', 15, '60.6'),
 ('brake times', 'mayr ROBA-servostop size 80', '20 ms at up to 1200 V across the coil, 90 ms with a diode', DS / 'revc/mayr-8981.pdf', 'mayr B.8981.EN', 18, '1200'),
 ('U9 branch switch driver', 'TPS48111-Q1', '3.5 to 80 V, precharge output, trips in under 1.6 us', DS / 'rev-e/tps4811.pdf', 'TI SLUSEE5E', 8, '80'),
 ('Q7 branch switch, Q8 clamp', 'CSD19532Q5B', '100 V, 4 mohm', DS / 'revc/csd19532q5b.pdf', 'TI SLPS414B', 1, '100'),
 ('U10 clamp comparator', 'TLV3202', 'two comparators', DS / 'revb/tlv3202.pdf', 'TI TLV3202', 1, 'TLV3202'),
 ('U13 24 V brake rail', 'LM5013', '6 to 100 V in, 3 to 3.5 A out', DS / 'revb/lm5013.pdf', 'TI SNVSCB3', 6, '100'),
 ('processor', 'STM32G474', 'reset low below 0.3 VDD, pull-up 25 to 55 kohm, 350 ns always accepted', RAW / 'schematics/stm32g474.pdf', 'ST DS12288 Rev 6', 133, 'Weak pull-up equivalent'),
 ('bus chips', 'TCAN1042HGV-Q1', 'bus pins survive 70 V', RAW / 'resetstop/tcan1042hgv.pdf', 'TI TCAN1042HGV-Q1', 1, '70'),
 ('output angle chip', 'MA600', 'PWM angle output, 1 kHz, 12 bit', RAW / 'torquecell/ma600.pdf', 'MPS MA600 Rev 1.0', 7, 'PWM'),
 ('D5 brake freewheel', 'ES1D', '200 V', RAW / 'stopspec/es1d.pdf', 'Vishay ES1', 1, '200 V'),
]


def main():
    rows, bad = ['place\tpart\trating used\tdocument\tpage\tfile sha256'], []
    for place, part, rating, f, doc, page, words in PARTS:
        if not f.exists(): bad.append(f'{part}: {f} missing'); continue
        t = re.sub(r'\s+', ' ', subprocess.run(['pdftotext', '-layout', '-f', str(page), '-l', str(page), str(f), '-'], capture_output=True, text=True).stdout)
        if words not in t: bad.append(f'{part}: "{words}" not on p. {page} of {f.name}')
        rows.append('\t'.join((place, part, rating, doc, str(page), hashlib.sha256(f.read_bytes()).hexdigest())))
    (HERE / 'parts.tsv').write_text('\n'.join(rows) + '\n'); print(len(rows) - 1, 'ratings.', bad or 'all found'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
