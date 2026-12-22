"""Generate build/faultwire/emu: the emulator of ../watchdog/prepare.py plus a log of one output pin, input pins held from outside,
and one more program, wire.rs. This file is the complete list of differences. SPDX-License-Identifier: Apache-2.0
"""
import importlib.util, pathlib, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = BASE / 'build/faultwire/emu'
spec = importlib.util.spec_from_file_location('watchdog_prepare', BASE / 'studies/watchdog/prepare.py'); wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(wd)
wd.OUT = OUT; apply = wd.fw.apply; write = wd.base.write


def once(text, old, new): assert text.count(old) == 1, (old, text.count(old)); return text.replace(old, new)


def soc():
    old, new = wd.SOC[0]
    new = once(new, '    pub gate_log: Vec<(u64, bool)>,\n', '''    pub gate_log: Vec<(u64, bool)>,
    /// One output pin (port, number), and (cycle, level) of its every change.
    pub watch_pin: Option<(u32, u32)>,
    pub pin_log: Vec<(u64, bool)>,
    /// Input pins held at a level from outside.
    pub held: Vec<((u32, u32), bool)>,
''')
    new = once(new, 'gate_log: Vec::new(), enable_low', 'gate_log: Vec::new(), watch_pin: None, pin_log: Vec::new(), held: Vec::new(), enable_low')
    # A reset makes the pin an input; the receiver sees that as a last change if it was high.
    new = once(new, '''        self.regs.retain(|a, _| TAMP_BKP''', '''        if self.wd.watch_pin.is_some_and(|p| self.reg(p.0 + GPIO_ODR) & (1 << p.1) != 0) {
            self.wd.pin_log.push((self.cycles, false));
        }
        self.regs.retain(|a, _| TAMP_BKP''')
    new = once(new, 'erase_s: self.wd.erase_s, gate_log:', 'erase_s: self.wd.erase_s, watch_pin: self.wd.watch_pin, pin_log: std::mem::take(&mut self.wd.pin_log),\n            held: std::mem::take(&mut self.wd.held), gate_log:')
    wd.SOC[0] = (old, new)
    i, = [k for k, (a, _) in enumerate(wd.SOC) if 'if self.board == Board::R5 {\n            // The expander is write only' in a]
    a, b = wd.SOC[i]; wd.SOC[i] = (a, once(b, '        // fw/moteus_hw.cc: drv8323_enable.\n', '''        if let Some(level) = self.wd.watch_pin.and_then(edge) {
            self.wd.pin_log.push((self.cycles, level));
        }
        // fw/moteus_hw.cc: drv8323_enable.
'''))
    wd.SOC.append(('            let high = if (base, pin) == EXPANDER_SDA && self.expander_ack {\n                false\n', '''            let held = self.wd.held.iter().find(|h| h.0 == (base, pin)).map(|h| h.1);
            let high = if (base, pin) == EXPANDER_SDA && self.expander_ack {
                false
            } else if !output && held.is_some() {
                held.unwrap()
'''))


def main():
    soc(); wd.main(); (OUT / 'src/bin/wd.rs').unlink()
    rename = lambda n: ('fn main() -> Res<()> {', f'#[allow(dead_code)]\nfn {n}_main() -> Res<()> {{')
    probe = apply('probe.rs', (BASE / 'emulator/crate/src/bin/probe.rs').read_text(), [rename('first'), ('        Ok(Self { m, board })\n', '        let mut b = Self { m, board };\n        fit_wires(&mut b)?;\n        Ok(b)\n')])
    # The watchdog study's faults, each with what the wire did.
    t = (BASE / 'studies/watchdog/wd.rs').read_text()
    t = once(t, *rename('wd'))
    t = once(t, '            println!(\n                "{{\\"kind\\":\\"clock\\",', '            let wire = b.wire(at);\n            println!(\n                "{{\\"kind\\":\\"clock\\",\\"wire\\":{wire},')
    t = once(t, '        println!(\n            "{{\\"kind\\":\\"stuck\\",', '        let wire = b.wire(at);\n        println!(\n            "{{\\"kind\\":\\"stuck\\",\\"wire\\":{wire},')
    t = once(t, '            b.m.soc.borrow_mut().wd.longest_feed_gap = 0;\n', '            b.m.soc.borrow_mut().wd.longest_feed_gap = 0;\n            b.m.soc.borrow_mut().wd.pin_log.clear();\n')
    t = once(t, '            let (feed, resets) = (b.m', '            let wire_gap = b.wire_gap();\n            let (feed, resets) = (b.m')
    t = once(t, '"{{\\"kind\\":\\"nuisance\\",', '"{{\\"kind\\":\\"nuisance\\",\\"motor_on\\":{running},\\"wire_gap_us\\":{wire_gap},')
    t = once(t, '            wd.erased.clear();\n', '            wd.erased.clear();\n            wd.pin_log.clear();\n')
    t = once(t, '        let resets: Vec<_> = b.m.resets[first_resets..]', '        let wire_gap = b.wire_gap();\n        let resets: Vec<_> = b.m.resets[first_resets..]')
    t = once(t, '"{{\\"kind\\":\\"save\\",', '"{{\\"kind\\":\\"save\\",\\"wire_gap_us\\":{wire_gap},')
    listing = (BASE / 'studies/watchdog/listing.rs').read_text()
    listing = once(listing, '        let every = (command_us * 170.0) as u64;\n', '        self.m.soc.borrow_mut().wd.pin_log.clear();\n        let every = (command_us * 170.0) as u64;\n')
    listing = once(listing, '        let took = (self.m.cpu', '        let wire_gap = self.wire_gap();\n        let took = (self.m.cpu')
    listing = once(listing, '"{{\\"kind\\":\\"listing\\",', '"{{\\"kind\\":\\"listing\\",\\"wire_gap_us\\":{wire_gap},')
    write(OUT / 'src/bin/wire.rs', '#![allow(dead_code)]\n' + probe + t + listing + (HERE / 'wire.rs').read_text())


if __name__ == '__main__': main()
