"""Generate build/image/emu: the emulator of ../watchdog/prepare.py with one more program, image.rs. No model of the
chip is changed; the only substitutions are the ones below. SPDX-License-Identifier: Apache-2.0
"""
import importlib.util, pathlib, shutil, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = BASE / 'build/image/emu'
spec = importlib.util.spec_from_file_location('watchdog_prepare', BASE / 'studies/watchdog/prepare.py'); wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(wd)
wd.OUT = OUT; apply = wd.fw.apply; write = wd.base.write
MAIN = 'fn main() -> Res<()> {'


def main():
    # The test only reads the registers of the gate driver.
    wd.SOC.append(('    gate_driver_regs: [u32; 16],\n', '    pub gate_driver_regs: [u32; 16],\n'))
    # and how many frames wait to be received.
    wd.SOC.append(('    can_rx: VecDeque<CanFrame>,\n', '    pub can_rx: VecDeque<CanFrame>,\n'))
    wd.main(); (OUT / 'src/bin/wd.rs').unlink()
    rename = lambda n: (MAIN, f'#[allow(dead_code)]\nfn {n}_main() -> Res<()> {{')
    # Every measurement of the earlier studies starts from Bench::new, so this switches everything on for all of them.
    probe = apply('probe.rs', (BASE / 'emulator/crate/src/bin/probe.rs').read_text(), [rename('first'),
        ('        Ok(Self { m, board })\n', '        let mut b = Self { m, board };\n        switch_on(&mut b)?;\n        Ok(b)\n')])
    ext = apply('ext.rs', (BASE / 'firmware/crate/ext.rs').read_text(), [rename('ext')])
    more = apply('more.rs', (BASE / 'firmware/crate/more.rs').read_text(), [rename('more')])
    stuck = apply('wd.rs', (BASE / 'studies/watchdog/wd.rs').read_text(), [rename('wd'),
        ('''    fn seconds(&mut self, seconds: f64) -> Res<()> {
        self.step_to(self.m.cpu.cycle_count + (seconds * HZ) as u64)
    }

''', '')])
    write(OUT / 'src/bin/image.rs', '#![allow(dead_code)]\n' + probe + ext + more + stuck + (HERE / 'image.rs').read_text())


if __name__ == '__main__': main()
