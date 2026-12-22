#!/usr/bin/env python3
"""Generate build/fwemu: the instrumented emulator of ../emulator/prepare.py plus the
further injections below, and a probe for our additions. This file is the complete list of
differences from ../emulator. With every injection at its default the numbers are the same.
SPDX: Apache-2.0
"""
import importlib.util
import pathlib
import shutil
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
OUT = BASE / "build/fwemu"
spec = importlib.util.spec_from_file_location("emulator_prepare", BASE / "emulator/prepare.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

SOC = [
    ("    pub current_counts: [Option<u32>; 3],\n}\n",
     '''    pub current_counts: [Option<u32>; 3],
    /// Each leg loses this much of every PWM period in the direction of its
    /// current, as both transistors are off for it.
    pub dead_time_s: f32,
    /// Standard deviation of the current reading, in counts.
    pub current_noise: f64,
    /// Standard deviation of the encoder, in turns.
    pub encoder_noise: f64,
    /// Once per turn error of the encoder, in turns.
    pub encoder_eccentric: f64,
    pub seed: std::cell::Cell<u64>,
}

impl Inject {
    /// Normally distributed enough: the sum of 12 uniform values.
    fn noise(&self, sigma: f64) -> f64 {
        if sigma == 0.0 {
            return 0.0;
        }
        let mut sum = -6.0;
        for _ in 0..12 {
            let mut x = self.seed.get();
            x ^= x << 13;
            x ^= x >> 7;
            x ^= x << 17;
            self.seed.set(x);
            sum += (x >> 11) as f64 / (1u64 << 53) as f64;
        }
        sum * sigma
    }
}
'''),
    ("#[derive(Debug, Clone, Copy)]\npub struct Inject {", "#[derive(Debug, Clone)]\npub struct Inject {"),
    ("            current_counts: [None; 3],\n        }\n",
     '''            current_counts: [None; 3],
            dead_time_s: 0.0,
            current_noise: 0.0,
            encoder_noise: 0.0,
            encoder_eccentric: 0.0,
            seed: std::cell::Cell::new(88172645463325252),
        }
'''),
    ('''            _ => self.encoder_position(),
        };
''', '''            _ => self.encoder_position(),
        };
        let turns = turns
            + self.inject.noise(self.inject.encoder_noise)
            + self.inject.encoder_eccentric * (turns * std::f64::consts::TAU).sin();
'''),
    ('''        if powered {
            // The motor sees''', '''        let mut duties = duties;
        if self.inject.dead_time_s != 0.0 {
            let s = attached.motor.state();
            for (d, i) in duties.iter_mut().zip([s.current_a, s.current_b, s.current_c]) {
                // Rounded off near zero, where ripple reverses the current.
                *d -= self.inject.dead_time_s / dt * (i / 0.1).clamp(-1.0, 1.0);
            }
        }
        if powered {
            // The motor sees'''),
    ('''            *reading = forced.unwrap_or(*reading);
''', '''            let noise = self.inject.noise(self.inject.current_noise);
            *reading = forced.unwrap_or((f64::from(*reading) + noise).round().max(0.0) as u32);
'''),
    ("    /// Read a register for inspection, without side effects.\n",
     '''    /// Set what a register without a model reads back as.
    pub fn poke(&mut self, addr: u32, value: u32) {
        self.regs.insert(addr, value);
    }

    /// Read a register for inspection, without side effects.
'''),
]

MOTOR = [
    ("    pub load_nm: f32,\n}\n", '''    pub load_nm: f32,
    /// Coulomb friction, sticking as well as sliding.
    pub friction_nm: f32,
}
'''),
    ("            load_nm: 0.0,\n", "            load_nm: 0.0,\n            friction_nm: 0.0,\n"),
    ("    /// Advance with the given phase to neutral voltages applied.\n",
     '''    /// The external load and friction over the next step. Friction opposes
    /// motion, but does no more than stop it.
    fn outside_nm(&self, dt_s: f32) -> f32 {
        if self.friction_nm == 0.0 {
            return self.load_nm;
        }
        // fw/test/spmsm_motor_simulator.h's rotor inertia.
        const J: f32 = 5.6e-5;
        let s = self.state();
        let push = s.torque_nm + self.load_nm;
        let to_stop = push + J * s.velocity_rev_s * std::f32::consts::TAU / dt_s;
        self.load_nm - to_stop.clamp(-self.friction_nm, self.friction_nm)
    }

    /// Advance with the given phase to neutral voltages applied.
'''),
    ("                volts[2],\n                self.load_nm,\n", "                volts[2],\n                self.outside_nm(dt_s),\n"),
    ("moteus_motor_step_hiz(self.handle, dt_s, self.load_nm)", "moteus_motor_step_hiz(self.handle, dt_s, self.outside_nm(dt_s))"),
]


def apply(name, text, substitutions):
    for old, new in substitutions:
        if text.count(old) != 1:
            sys.exit(f"{name}: anchor found {text.count(old)} times, expected 1:\n{old}")
        text = text.replace(old, new)
    return text


def main():
    for source in base.VENDOR.glob("*.rs"):
        name = source.name
        if name == "main.rs":
            base.write(OUT / "src/bin/emulator.rs", source.read_text())
            continue
        first = {"soc.rs": base.SOC, "machine.rs": base.MACHINE}.get(name, [])
        second = {"soc.rs": SOC, "motor.rs": MOTOR}.get(name, [])
        base.write(OUT / "src" / name, apply(name, base.patch(name, first), second))
    crate = BASE / "emulator/crate"
    toml = (crate / "Cargo.toml").read_text().replace("../../vendor", str(BASE / "vendor"))
    base.write(OUT / "Cargo.toml", toml)
    base.write(OUT / "build.rs", (crate / "build.rs").read_text())
    # Our probe goes on from the first round's: same bench, more measurements.
    probe = apply("probe.rs", (crate / "src/bin/probe.rs").read_text(),
                  [("fn main() -> Res<()> {", "#[allow(dead_code)]\nfn first_main() -> Res<()> {")])
    base.write(OUT / "src/bin/ext.rs", probe + (HERE / "crate/ext.rs").read_text())
    # And once more, so that adding a measurement leaves the ext program as it was.
    ext = apply("ext.rs", (HERE / "crate/ext.rs").read_text(),
                [("fn main() -> Res<()> {", "#[allow(dead_code)]\nfn ext_main() -> Res<()> {")])
    base.write(OUT / "src/bin/more.rs", probe + ext + (HERE / "crate/more.rs").read_text())
    shutil.copy(crate / "Cargo.lock", OUT / "Cargo.lock") if (crate / "Cargo.lock").exists() \
        else shutil.copy(BASE / "build/emu/Cargo.lock", OUT / "Cargo.lock")


if __name__ == "__main__":
    main()
