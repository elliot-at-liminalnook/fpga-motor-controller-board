// SPDX-License-Identifier: Apache-2.0
//! OUR motor, gear, brake and supply capacitor for the maker's processor model. Replaces src/motor.rs of the emulator COPY that prepare.py makes.
//! The maker's own model has one small motor, no gear and no friction that can hold at rest. Here friction is stepped together with
//! the rotor every 2 us, with the law of ../../bench/plant.hpp (FricP::step, MechP), so levels 0 and 1 share it: their agreement says nothing about that law.
//! Bridge: average voltage over one PWM period, no dead time, no ripple. All transistors off: the current is gone at once and its energy goes into the capacitor, no diodes after that (true while the motor's own voltage stays below the supply).
const TAU: f64 = std::f64::consts::TAU;
const PC: [f64; 3] = [1.0, -0.5, -0.5];
const PS: [f64; 3] = [0.0, 0.866_025_403_784_438_6, -0.866_025_403_784_438_6];

#[derive(Debug, Default, Clone, Copy)]
pub struct MotorState { pub current_a: f32, pub current_b: f32, pub current_c: f32, pub position_rev: f32, pub velocity_rev_s: f32, pub torque_nm: f32 }
#[derive(Debug, Default, Clone, Copy)]
pub struct MotorParams { pub pole_pairs: i32, pub resistance_ohm: f32, pub inductance_h: f32, pub kv: f32 }

/// Dahl friction that sticks: the torque follows a bristle that bends over `PRE` rad of the shaft.
#[derive(Debug, Default, Clone, Copy)]
struct Bristle { z: f64 }
const PRE: f64 = 2e-3;
impl Bristle {
    fn step(&mut self, w: f64, h: f64, level: f64, inertia: f64) -> f64 {
        if level <= 0.0 { self.z = 0.0; return 0.0; }
        let (e, s0) = ((-(w / 0.5) * (w / 0.5)).exp(), level / PRE);
        let zs = PRE;
        let z1 = if w != 0.0 { let t = zs.copysign(w); t + (self.z - t) * (-w.abs() * h / zs).exp() } else { self.z };
        let f = s0 * 0.5 * (self.z + z1) + 0.6 * (s0 * inertia).sqrt() * e * (z1 - self.z) / h;
        self.z = z1;
        f
    }
}

#[derive(Debug, Clone, Copy)]
pub struct Plant { pub pp: f64, pub r: f64, pub l: f64, pub kt: f64, pub half_a: f64, pub j: f64, pub ratio: f64, pub k: f64, pub d: f64, pub lash: f64, pub f0: f64, pub f1: f64, pub cap: f64, pub lead: f64 }

#[derive(Debug, Default, Clone, Copy)]
pub struct Sums { pub t: f64, pub gear: f64, pub amps: f64, pub steps: u64, pub e: [f64; 7] }      // e, J: supply, lead, copper, friction and brake, gear work on the link, gear damper, bridge input

pub struct Motor {
    pub load_nm: f32, pub friction_nm: f32,
    pub p: Plant, pub brake: f64, pub branch_v: f64, pub cap_v: f64, pub connected: bool,
    pub q: f64, pub qd: f64, pub at: f64,                        // the link: angle at time `at`, and its speed
    pub t: f64, pub id: f64, pub iq: f64, pub th: f64, pub w: f64, pub sums: Sums, pub peak: f64,
    fric: Bristle, hold: Bristle, tq: f64,
    /// PLANTED FAULT: the bridge gives this share of full voltage (0.95 of the bus over the root of 3), 90 degrees ahead of the magnet and
    /// turning with it, whatever the program writes. The program's "all off" still works. As shim/doors.h at level 1.
    pub wrong: Option<f64>,
}

impl Motor {
    pub fn new() -> Self {
        let p = Plant { pp: 7.0, r: 0.05, l: 3e-5, kt: 0.0273, half_a: 0.0, j: 5.6e-5, ratio: 1.0, k: 0.0, d: 0.0, lash: 0.0, f0: 0.0, f1: 0.0, cap: 1.2e-3, lead: 0.01 };
        Self { load_nm: 0.0, friction_nm: 0.0, p, brake: 0.0, branch_v: 24.0, cap_v: 24.0, connected: true, q: 0.0, qd: 0.0, at: 0.0, t: 0.0, id: 0.0, iq: 0.0, th: 0.0, w: 0.0, sums: Sums::default(), peak: 0.0, fric: Bristle::default(), hold: Bristle::default(), tq: 0.0, wrong: None }
    }
    pub fn params() -> MotorParams { MotorParams::default() }

    pub fn set(&mut self, name: &str, v: f64) -> Result<(), String> {
        let p = &mut self.p;
        *match name { "pp" => &mut p.pp, "r" => &mut p.r, "l" => &mut p.l, "kt" => &mut p.kt, "half_a" => &mut p.half_a, "j" => &mut p.j, "ratio" => &mut p.ratio, "k" => &mut p.k, "d" => &mut p.d, "lash" => &mut p.lash,
            "f0" => &mut p.f0, "f1" => &mut p.f1, "cap" => &mut p.cap, "lead" => &mut p.lead, _ => return Err(format!("no plant value called {name}")) } = v;
        Ok(())
    }
    pub fn place(&mut self, q: f64, load: f64) {
        let p = self.p;
        self.q = q;
        self.th = p.ratio * (q + if p.k > 0.0 && load != 0.0 { load / p.k + (0.5 * p.lash).copysign(load) } else { 0.0 });
    }
    fn kept(&self) -> f64 { if self.p.half_a > 0.0 { let u = self.iq / self.p.half_a; 1.0 / (1.0 + u * u) } else { 1.0 } }
    fn stretch(&self, t: f64) -> f64 { let x = self.th / self.p.ratio - (self.q + self.qd * (t - self.at)); let h = 0.5 * self.p.lash; if x > h { x - h } else if x < -h { x + h } else { 0.0 } }
    /// Joules stored now: capacitor, winding, rotor, gear spring.
    pub fn stored(&self) -> [f64; 4] { let (p, z) = (self.p, self.stretch(self.t)); [0.5 * p.cap * self.cap_v * self.cap_v, 0.75 * p.l * (self.id * self.id + self.iq * self.iq), 0.5 * p.j * self.w * self.w, 0.5 * p.k * z * z] }

    fn go(&mut self, dt: f64, volts: Option<[f64; 3]>) {
        let n = (dt / 2e-6).ceil().max(1.0); let h = dt / n; let p = self.p; let flux = p.kt / (1.5 * p.pp);
        for _ in 0..n as usize {
            let g = self.kept(); let mut amps = 0.0; let mut torque = 0.0;
            if let Some(v) = volts {
                let we = p.pp * self.w; let a = p.pp * (self.th + 0.5 * h * self.w); let (c, s) = (a.cos(), a.sin());
                let (mut vd, mut vq) = (0.0, 0.0);
                if let Some(s) = self.wrong { vq = s * 0.95 * self.cap_v / 3f64.sqrt(); } else {
                for x in 0..3 { vd += 2.0 / 3.0 * (c * PC[x] + s * PS[x]) * v[x]; vq -= 2.0 / 3.0 * (s * PC[x] - c * PS[x]) * v[x]; } }
                let slope = |d: f64, q: f64| ((vd - p.r * d + we * p.l * q) / p.l, (vq - p.r * q - we * (p.l * d + flux * g)) / p.l);
                let (d0, q0) = (self.id, self.iq); let (a1, b1) = slope(d0, q0); let (dm, qm) = (d0 + 0.5 * h * a1, q0 + 0.5 * h * b1); let (a2, b2) = slope(dm, qm);
                self.id = d0 + h * a2; self.iq = q0 + h * b2; torque = p.kt * g * qm; let power = 1.5 * (vd * dm + vq * qm); amps = power / self.cap_v.max(1.0);
                self.sums.e[2] += 1.5 * p.r * (dm * dm + qm * qm) * h; self.sums.e[6] += power * h;
            } else { let e = 0.75 * p.l * (self.id * self.id + self.iq * self.iq); self.cap_v = (self.cap_v * self.cap_v + 2.0 * e / p.cap).sqrt(); self.sums.e[6] -= e; self.id = 0.0; self.iq = 0.0; }
            self.tq = torque;
            // capacitor behind the lead, exact for a constant bridge current over the step
            let into = if self.connected { let end = self.branch_v - p.lead * amps; let x = (-h / (p.lead * p.cap)).exp(); let v1 = end + (self.cap_v - end) * x; let i = p.cap * (v1 - self.cap_v) / h + amps; self.cap_v = v1; i } else { self.cap_v -= h * amps / p.cap; 0.0 };
            self.sums.amps += into * h; self.sums.e[0] += self.branch_v * into * h; self.sums.e[1] += p.lead * into * into * h;
            // gear, friction, brake, rotor
            let z = self.stretch(self.t + 0.5 * h) + 0.5 * h * self.w / p.ratio; let mut gear = 0.0;
            let mut rate = 0.0;
            if z != 0.0 && self.stretch(self.t) != 0.0 { rate = self.w / p.ratio - self.qd; gear = p.k * z + p.d * rate; if gear * z < 0.0 { gear = 0.0; } }
            let f = self.fric.step(self.w, h, (p.f0 + p.f1 * gear.abs()) / p.ratio, p.j) + self.hold.step(self.w, h, self.brake, p.j);
            let w1 = self.w + h * (torque - f - gear / p.ratio) / p.j; let v = 0.5 * (self.w + w1); self.th += h * v; self.w = w1; self.t += h;
            let _ = rate; self.sums.e[3] += f * v * h; self.sums.e[4] += gear * self.qd * h; self.sums.e[5] += gear * (v / p.ratio - self.qd) * h; self.sums.gear += gear * h; self.sums.t += h;
        }
        self.sums.steps += 1; let s = self.state(); self.peak = self.peak.max(f64::from(s.current_a.abs().max(s.current_b.abs()).max(s.current_c.abs())));
    }
    pub fn step(&mut self, dt_s: f32, volts: [f32; 3]) { self.go(f64::from(dt_s), Some(volts.map(f64::from))); }
    pub fn step_hiz(&mut self, dt_s: f32) { self.go(f64::from(dt_s), None); }
    pub fn state(&self) -> MotorState {
        let a = self.p.pp * self.th; let (c, s) = (a.cos(), a.sin());
        let i = |x: usize| ((c * PC[x] + s * PS[x]) * self.id - (s * PC[x] - c * PS[x]) * self.iq) as f32;
        MotorState { current_a: i(0), current_b: i(1), current_c: i(2), position_rev: (self.th / TAU) as f32, velocity_rev_s: (self.w / TAU) as f32, torque_nm: self.tq as f32 }
    }
}
impl Default for Motor { fn default() -> Self { Self::new() } }
