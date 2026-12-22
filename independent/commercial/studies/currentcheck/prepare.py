"""Generate build/currentcheck-r2/emu: the emulator of ../faultwire/prepare.py plus the planted faults below and one more program, current.rs.
This file is the complete list of differences. SPDX-License-Identifier: Apache-2.0
"""
import importlib.util, pathlib, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = BASE / 'build/currentcheck-r2/emu'
spec = importlib.util.spec_from_file_location('faultwire_prepare', BASE / 'studies/faultwire/prepare.py'); fw = importlib.util.module_from_spec(spec); spec.loader.exec_module(fw)
fw.OUT = fw.wd.OUT = OUT; once = fw.once


theirs = fw.soc


def soc():
    theirs(); old, new = fw.wd.SOC[0]
    new = once(new, '    pub gate_log: Vec<(u64, bool)>,\n', '''    pub gate_log: Vec<(u64, bool)>,
    /// PLANTED FAULTS of studies/currentcheck. The bridge gives this share of the bus voltage, 90 degrees ahead of the magnet and
    /// turning with it, whatever the program writes. 0: healthy. The program's "all off" still works.
    pub wild: f32,
    /// The gate driver ignores its "all off" input.
    pub ignores_off: bool,
    /// What each current channel does to its reading, in codes from the middle: gain, then offset.
    pub channel_gain: [f32; 3],
    pub channel_offset: [f32; 3],
    /// Slow noise shared by a phase for many readings, in codes: size, corner in Hz, and its state.
    pub slow_codes: f64,
    pub slow_hz: f64,
    slow: [f64; 3],
''')
    new = once(new, 'gate_log: Vec::new(), watch_pin', 'gate_log: Vec::new(), wild: 0.0, ignores_off: false, channel_gain: [1.0; 3], channel_offset: [0.0; 3], slow_codes: 0.0, slow_hz: 100.0, slow: [0.0; 3], watch_pin')
    fw.wd.SOC[0] = (old, new)
    fw.wd.SOC.append(('''        let attached = self.motor.as_mut().unwrap();
        let mut duties = duties;
''', '''        let powered = powered || (self.wd.ignores_off && !self.wd.asleep);
        let attached = self.motor.as_mut().unwrap();
        let mut duties = duties;
        if self.wd.wild != 0.0 {
            // The inverse Park and Clarke transforms of fw/test/spmsm_motor_simulator.h, with v_d = 0.
            let turn = attached.motor.state().position_rev * Motor::params().pole_pairs as f32;
            let (sin, cos) = ((turn - turn.floor()) * std::f32::consts::TAU).sin_cos();
            let q = self.wd.wild / 3f32.sqrt();
            duties = [0.5 - q * sin, 0.5 + q * (0.5 * sin + 0.866_025_4 * cos), 0.5 + q * (0.5 * sin - 0.866_025_4 * cos)];
        }
'''))
    fw.wd.SOC.append(('''            *reading = forced.unwrap_or((f64::from(*reading) + noise).round().max(0.0) as u32);
''', '''            *reading = forced.unwrap_or((f64::from(*reading) + noise).round().max(0.0) as u32);
        }
        let wander = if self.wd.slow_codes > 0.0 { (-std::f64::consts::TAU * self.wd.slow_hz * f64::from(dt)).exp() } else { 0.0 };
        for (i, reading) in attached.adc_counts.iter_mut().enumerate() {
            if self.inject.current_counts[i].is_some() { continue; }
            if wander > 0.0 { self.wd.slow[i] = wander * self.wd.slow[i] + self.inject.noise(self.wd.slow_codes * (1.0 - wander * wander).sqrt()); }
            let x = (*reading as f32 - ADC_DEFAULT as f32) + self.wd.channel_offset[i] + self.wd.slow[i] as f32;
            *reading = (ADC_DEFAULT as f32 + x).round().clamp(0.0, 4095.0) as u32;
'''))

    # A weaker amplifier also reaches further before the converter clips, so the gain belongs before the clipping. (First version: after it.)
    for i, c in enumerate('abc'): fw.wd.SOC.append((f'            counts(state.current_{c}),\n', f'            counts(state.current_{c} * self.wd.channel_gain[{i}]),\n'))


def main():
    fw.soc = soc; fw.main(); wire = OUT / 'src/bin/wire.rs'; t = wire.read_text(); wire.unlink()
    t = once(t, "\nfn main() -> Res<()> {\n    let a: Vec<String> = std::env::args().skip(1).collect();\n    if a.len() < 5 { return Err(\"usage: wire", "\nfn wire_main() -> Res<()> {\n    let a: Vec<String> = std::env::args().skip(1).collect();\n    if a.len() < 5 { return Err(\"usage: wire")
    # Every measurement of the earlier studies starts from Bench::new, which calls this. It now also switches the check on.
    t = once(t, 'fn fit_wires(b: &mut Bench) -> Res<()> {\n', 'fn fit_wires(b: &mut Bench) -> Res<()> {\n    switch_on(b)?;\n')
    fw.write(OUT / 'src/bin/current.rs', t + (HERE / 'current.rs').read_text())


if __name__ == '__main__': main()
