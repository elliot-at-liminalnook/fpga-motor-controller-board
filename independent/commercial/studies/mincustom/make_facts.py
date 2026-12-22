"""Datasheet numbers used by this study, each with document, page and a phrase that must be on that page.

    bin/light python3 -B -m studies.mincustom.make_facts     (from independent/commercial)

Checks each phrase against the stored PDF and records its hash. Writes facts.json.
"""
import hashlib, json, re, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; DS = ROOT.parents[1] / 'docs/datasheets'; RAW = ROOT / 'data/raw'
DOC = {'stm32': (RAW / 'schematics/stm32g474.pdf', 'ST DS12288 Rev 6'), 'rm0440': (RAW / 'schematics/rm0440.pdf', 'ST RM0440 Rev 9'),
       'drv8353': (RAW / 'schematics/drv8353.pdf', 'TI SLVSDY6A'), 'drv8323': (DS / 'revc/drv8323.pdf', 'TI DRV832x'),
       'lvc07': (RAW / 'mincustom/sn74lvc1g07.pdf', 'TI SCES296AG'), 'isom': (RAW / 'mincustom/isom8110.pdf', 'TI SLLSFS9G'),
       'lvc08': (RAW / 'mincustom/sn74lvc08a.pdf', 'TI SN74LVC08A'), 'tps4811': (RAW / 'architecture/ti-tps4811/source.pdf', 'TI SLUSEE5E'),
       'csd': (RAW / 'architecture/ti-csd19532/source.pdf', 'TI SLPS414B'), 'tlv3202': (RAW / 'architecture/ti-tlv3202/source.pdf', 'TI TLV3202'),
       'ina241': (DS / 'revc/ina241a.pdf', 'TI INA241A'), 'fet': (RAW / 'fets/FDMT80080DC-D.pdf', 'onsemi FDMT80080DC'),
       'v10p10': (DS / 'vishay_v10p10.pdf', 'Vishay V10P10'), 'zs': (DS / 'revc/panazs.pdf', 'Panasonic EEH-ZS'),
       'ma600': (RAW / 'torquecell/ma600.pdf', 'MPS MA600 Rev 1.0'), 'wdt': (RAW / 'architecture/ti-tps3431/source.pdf', 'TI SNVSB66A')}
FACTS = [  # name, value, document, page, words that must be on the page
    ('Reset pin low level, at most 0.3 of the supply', '0.3 x VDD', 'stm32', 133, 'NRST input low level'),
    ('Reset pin pull-up', '25 to 55 kohm', 'stm32', 133, 'Weak pull-up equivalent'),
    ('Reset pulse always accepted', 'longer than 350 ns', 'stm32', 133, 'NRST input not filtered'),
    ('PC13 to PC15 can sink only', '3 mA', 'stm32', 72, 'limited amount of current (3 mA)'),
    ('A low reset pin resets the whole processor', '', 'rm0440', 270, 'A low level on the NRST pin (external reset)'),
    ('An option setting can turn the reset pin into an ordinary pin', '', 'rm0440', 271, 'The reset function of the'),
    ('Processor pins float during reset', 'analog mode', 'rm0440', 348, 'most of the I/O ports'),
    ('Driver input pull-down', '100 kohm typical', 'drv8353', 12, 'Pulldown resistance'),
    ('Driver input counts as low below', '0.8 V', 'drv8353', 12, 'Input logic low voltage'),
    ('Driver input to gate', '200 ns typical', 'drv8353', 12, 'Propagation delay'),
    ('Driver sleep after its enable falls', '1 ms maximum', 'drv8353', 12, 'ENABLE = 0 V to device sleep mode'),
    ('All-off when the shared low-side input is low, 3-input mode', 'Hi-Z', 'drv8353', 30, '3x PWM Mode Truth Table'),
    ('Driver overcurrent filter as moteus sets it', '4 us', 'drv8353', 16, 'overcurrent deglitch time'),
    ('Lowest shunt trip in the driver', '0.25 V', 'drv8353', 16, 'VSENSE overcurrent trip'),
    ('A new PWM edge clears an overcurrent stop in cycle-by-cycle mode', '', 'drv8353', 51, 'PWM inputs will clear an existing overcurrent fault'),
    ('That clearing applies only in automatic-retry mode', 'moteus ships latched mode', 'drv8353', 61, 'Active only when OCP_MODE = 01b'),
    ('In latched mode a clear command or enable pulse is needed', '', 'drv8353', 51, 'a clear faults command is issued'),
    ('Shortest overcurrent filter', '1 us', 'drv8353', 62, '00b = Overcurrent deglitch of 1'),
    ('DRV8323 (moteus c1) input pull-down', '100 kohm typical', 'drv8323', 14, 'Pulldown resistance'),
    ('Open-drain buffer output', '0.4 V at 16 mA', 'lvc07', 6, 'IOL = 16 mA'),
    ('Open-drain buffer is harmless unpowered', 'Ioff', 'lvc07', 9, 'partial-power-down'),
    ('Opto-emulator storage time, 1.6 mA, 4.7 kohm', '21 us typical', 'isom', 11, 'Storage time'),
    ('AND gate delay to 125 C', '5.5 ns maximum', 'lvc08', 8, '3.3V'),
    ('Branch driver short-circuit trip', '1.6 us maximum', 'tps4811', 10, 'Short-circuit protection propagation'),
    ('Branch driver off on command', '1 us maximum', 'tps4811', 10, 'INP Turn OFF propagation Delay'),
    ('Branch driver source pin', '-30 to 100 V', 'tps4811', 7, 'SRC to GND'),
    ('Branch driver supply pin', '-1 to 100 V', 'tps4811', 7, 'VS, CS+, CS'),
    ('Branch driver can latch off or retry', '', 'tps4811', 16, 'latch-off fault behavior'),
    ('Branch switch avalanche energy', '274 mJ at 74 A', 'csd', 1, 'Avalanche Energy, single pulse'),
    ('Branch switch voltage', '100 V', 'csd', 3, 'Drain-to-Source Voltage'),
    ('Branch switch pulsed current', '400 A for pulses up to 100 us', 'csd', 1, 'Pulse duration'),
    ('Comparator delay over temperature', '55 ns maximum', 'tlv3202', 5, 'Propagation delay time'),
    ('Current amplifier bandwidth', '1.1 MHz', 'ina241', 6, 'Bandwidth'),
    ('Current amplifier offset, 20 V/V', '15 uV maximum', 'ina241', 5, 'Offset voltage, input-referred'),
    ('x1 transistor resistance', '1.06 typical, 1.35 maximum, 2.22 mohm maximum at 125 C', 'fet', 2, 'TJ = 125'),
    ('x1 transistor pulsed current', '1453 A', 'fet', 1, 'Pulsed (Note 4)'),
    ('Output diode single surge', '180 A for a 10 ms half sine', 'v10p10', 1, '10 ms single half sine-wave'),
    ('Angle chip sends its angle as a pulse width', '1 kHz, 12 bits', 'ma600', 7, 'PWM resolution'),
    ('Pulse output has its own pin, apart from the SPI pins', 'interface setting 001', 'ma600', 36, 'IO Matrix'),
    ('Watcher processor has three CAN FD controllers', '3', 'stm32', 2, '3 x FDCAN controller'),
    ('Input capacitor 150 uF 63 V, series resistance', '15 mohm', 'zs', None, 'EEHZS1J151V'),
    ('TPS3431 watchdog, shortest capacitor setting', '62.74 ms: too slow here', 'wdt', 4, '62.74 ms'),
]


def page_text(pdf, page):
    a = [] if page is None else ['-f', str(page), '-l', str(page)]
    return re.sub(r'\s+', ' ', subprocess.run(['pdftotext', '-layout', *a, str(pdf), '-'], capture_output=True, text=True, check=True).stdout)


def report():
    out = []
    for name, value, doc, page, words in FACTS:
        pdf, title = DOC[doc]; found = re.sub(r'\s+', ' ', words).lower() in page_text(pdf, page).lower()
        out.append(dict(fact=name, value=value, document=title, page=page, phrase=words, phrase_on_page=found))
    return dict(label='documented by the part maker', facts=out,
                files={t: dict(file=str(p.relative_to(ROOT.parents[1])), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p, t in DOC.values()})


if __name__ == '__main__':
    d = report(); (HERE / 'facts.json').write_text(json.dumps(d, indent=1) + '\n')
    print([(f['fact'], f['page']) for f in d['facts'] if not f['phrase_on_page']], len(d['facts']))
