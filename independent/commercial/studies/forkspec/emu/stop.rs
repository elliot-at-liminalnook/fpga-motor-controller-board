//! The unmodified moteus firmware on a board that has our stop circuit between processor and gate driver. JSON lines.
//! SPDX-License-Identifier: Apache-2.0
//!
//!   stop ELF BOARD SCENARIO WIRING NFAULT
//!     WIRING  latch  ENABLE goes through a flip-flop that the processor's ENABLE edge sets and a missing RUN clears; the all-off line is gated by RUN itself
//!             plain  the two gates follow RUN directly (the design we reject: planted failure)
//!             hiz    only the all-off line is gated, as in topics/FAULTWIRE.md
//!     NFAULT  low    the driver holds nFAULT low 400 to 1000 us after its enable falls (DRV8323 p. 51-52, "up to")
//!             quiet  it never does (worst case)
//!
//! Vendor code executed: the firmware image, unchanged. Vendor model: processor, motor (mj5208). Ours: everything in `wire`.
use moteus_emulator::motor::Motor;
use moteus_emulator::soc::CanFrame;
use moteus_emulator::{Board, Machine};
type Res<T> = Result<T, String>;
const US: u64 = 170;
const MS: u64 = 170_000;
const GPIOB_ODR: u32 = 0x4800_0414;

fn frame(mut data: Vec<u8>) -> CanFrame {
    data.extend([0x1c, 0x04, 0x00, 0x11, 0x0f]);
    let size = [8, 12, 16, 20, 24, 32, 48, 64].into_iter().find(|&l| l >= data.len()).unwrap();
    data.resize(size, 0x50);
    CanFrame { id: 0x8001, extended: true, data }
}
fn go(pos: f32) -> Vec<u8> {
    let mut d = vec![0x01, 0x00, 10, 0x0c, 5, 0x20];
    for x in [pos, 0.0, 0.0, 1.0, 1.0] { d.extend(x.to_le_bytes()); }
    d
}
fn halt() -> Vec<u8> { vec![0x01, 0x00, 0x00] }

struct Rig {
    m: Machine, run: bool, q: bool, wiring: String, quiet: bool,
    was_en: bool, drv: bool, since: u64, slept: bool,
    /// Outputs able to switch, in instructions and first time; and "input high while the driver is awake in its power-up mode".
    on: bool, on_steps: u64, danger: u64,
    health: bool, edges: u64, last_edge: u64, gap: u64,
    fault: i8, mode: f32, next: u64,
}
impl Rig {
    fn new(elf: &str, board: Board, wiring: &str, quiet: bool, run: bool) -> Res<Self> {
        let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
        let mut m = Machine::new(&image, board)?;
        m.run_isrs(100, 50_000_000)?;
        m.attach_motor()?;
        m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862);
        let p = Motor::params();
        for (k, v) in [("motor.poles", (2 * p.pole_pairs) as f32), ("motor.resistance_ohm", p.resistance_ohm), ("motor.inductance_d_H", p.inductance_h),
                       ("motor.inductance_q_H", p.inductance_h), ("motor.Kv", p.kv)] { m.command(&format!("conf set {k} {v}"))?; }
        for k in ["min", "max"] { m.command(&format!("conf set servopos.position_{k} nan"))?; }
        Ok(Self { m, run, q: false, wiring: wiring.into(), quiet, was_en: false, drv: false, since: 0, slept: true, on: false, on_steps: 0, danger: 0,
                  health: false, edges: 0, last_edge: 0, gap: 0, fault: 0, mode: 0.0, next: 0 })
    }
    fn now(&self) -> u64 { self.m.cpu.cycle_count }
    /// Our circuit and the driver chip's sleep, evaluated after every instruction.
    fn wire(&mut self) {
        let now = self.now();
        let mut soc = self.m.soc.borrow_mut();
        let (en, hiz, pwm, mode) = soc.bridge();
        match self.wiring.as_str() {
            "latch" => { if en && !self.was_en { self.q = true } if !self.run { self.q = false } }
            _ => self.q = self.run,
        }
        self.was_en = en;
        let drv = en && (self.q || self.wiring == "hiz");
        let open = hiz && self.run;                                          // the all-off gate follows RUN itself, not the latch, so no single gate is shared
        if drv != self.drv { self.drv = drv; self.since = now; if drv { self.slept = false } }
        let t = now - self.since;
        if !drv && !self.slept && t > 40 * US { soc.gate_driver_sleep(); self.slept = true; }
        soc.inject.gate_miso = if drv { None } else { Some(true) };          // the bus is off in sleep and the line has a pull-up
        soc.inject.gate_nfault_low = !self.quiet && ((!drv && t > 400 * US && t < 1000 * US) || (drv && t < 900 * US));
        self.on = drv && if mode == 1 { open } else { pwm || open };
        soc.inject.gate_outputs_dead = !self.on;
        self.on_steps += u64::from(self.on);
        self.danger += u64::from(drv && mode != 1 && (pwm || open));
        let h = drv && soc.peek(GPIOB_ODR) & 4 != 0;                         // PB2, the angle chip's select line
        if h != self.health { self.health = h; self.edges += 1; self.gap = self.gap.max(now - self.last_edge); self.last_edge = now; }
    }
    /// Run for `us`, host sending `what` every millisecond. Returns (time outputs were last able to switch, time ENABLE left the processor low, first fault seen, last health edge), us from the start.
    fn go(&mut self, us: u64, what: Option<Vec<u8>>) -> Res<[Option<f64>; 4]> {
        let t0 = self.now(); let mut out = [None; 4]; let f0 = self.fault;
        let at = |n: u64| Some((n - t0) as f64 / US as f64);
        while self.now() < t0 + us * US {
            if self.now() >= self.next {
                self.next = self.now() + MS;
                let mut soc = self.m.soc.borrow_mut();
                for f in std::mem::take(&mut soc.can_tx) {
                    if f.data.len() >= 22 && f.data[0] == 0x2c { self.mode = f32::from_le_bytes(f.data[3..7].try_into().unwrap()); self.fault = f.data[21] as i8; }
                }
                if let Some(w) = &what { soc.can_send(frame(w.clone())); }
            }
            self.m.step()?;
            let e = self.edges; let was = self.was_en;
            self.wire();
            if self.on { out[0] = at(self.now()); }
            if was && !self.was_en && out[1].is_none() { out[1] = at(self.now()); }
            if self.fault != f0 && out[2].is_none() { out[2] = at(self.now()); }
            if self.edges != e { out[3] = at(self.now()); }
        }
        Ok(out)
    }
    fn freeze(&mut self, us: u64) {
        for _ in 0..us * US / 100 {
            self.m.cpu.cycle_count += 100;
            { let mut soc = self.m.soc.borrow_mut(); soc.cycles = self.m.cpu.cycle_count; soc.tick(); }
            self.wire();
        }
    }
    fn say(&mut self, step: &str, x: [Option<f64>; 4]) {
        let s = |v: Option<f64>| v.map_or("null".into(), |v| format!("{v:.2}"));
        println!("{{\"step\":\"{step}\",\"outputs_on\":{},\"on_steps\":{},\"danger\":{},\"latch\":{},\"mode\":{},\"fault\":{},\"last_on_us\":{},\"enable_low_us\":{},\"fault_seen_us\":{},\"last_health_us\":{},\"edges\":{},\"gap_us\":{:.2}}}",
            self.on, self.on_steps, self.danger, self.q, self.mode, self.fault, s(x[0]), s(x[1]), s(x[2]), s(x[3]), self.edges, self.gap as f64 / US as f64);
        self.zero();
    }
    fn zero(&mut self) { self.on_steps = 0; self.danger = 0; self.edges = 0; self.gap = 0; self.last_edge = self.now(); }
}
fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [elf, board, what, wiring, nf] = a.as_slice() else { return Err("usage: stop ELF BOARD stop|glitch|frozen|lost|hasty|boot latch|plain|hiz low|quiet".into()) };
    let mut r = Rig::new(elf, Board::from_name(board).ok_or("board")?, wiring, nf == "quiet", what != "boot")?;
    let x = r.go(20_000, Some(go(0.05)))?; r.say("commands from power-up", x);
    if what == "boot" {
        r.run = true; let x = r.go(10_000, Some(go(0.05)))?; r.say("RUN appears, host keeps commanding", x);
        let x = r.go(20_000, Some(halt()))?; r.say("host sends stop", x);
        let x = r.go(25_000, Some(go(0.05)))?; r.say("host commands again", x);
        return Ok(());
    }
    let x = r.go(20_000, Some(go(0.05)))?; r.say("healthy", x);
    if what == "lost" {                    // a short supply dip has put the driver back into its power-up mode while the program is frozen
        r.freeze(100); r.m.soc.borrow_mut().gate_driver_sleep(); r.freeze(1); r.run = false; r.freeze(45); r.zero(); r.freeze(5_000); r.say("driver lost its settings, program frozen, RUN removed", [None; 4]);
        return Ok(());
    }
    if what == "hasty" {                   // the host is told "stop" and "go" again before the firmware has finished its own shutdown
        r.run = false; let x = r.go(1_000, Some(go(0.05)))?; r.run = true; r.say("RUN away for 1 ms", x);
        let x = r.go(1_500, Some(halt()))?; r.say("host sends stop for 1.5 ms only", x);
        let x = r.go(40_000, Some(go(0.05)))?; r.say("host commands again", x);
        let x = r.go(20_000, Some(halt()))?; r.say("host sends stop for 20 ms", x);
        let x = r.go(25_000, Some(go(0.05)))?; r.say("host commands once more", x);
        return Ok(());
    }
    if what == "frozen" {
        r.freeze(1_000); r.say("frozen, RUN present", [None; 4]);
        r.run = false; r.freeze(1); r.on_steps = 0; r.danger = 0; r.freeze(5_000); r.say("frozen, RUN removed", [None; 4]);
        r.run = true; r.freeze(5_000); r.say("frozen, RUN back", [None; 4]);
        return Ok(());
    }
    // A few instants within one switching period, so that the answer does not rest on one phase.
    r.go(37, None)?; r.zero(); r.run = false; let x = if what == "glitch" { let y = r.go(10, None)?; r.run = true; r.say("RUN away for 10 us", y); r.go(20_000, Some(go(0.05)))? } else { r.go(20_000, Some(go(0.05)))? };
    r.say(if what == "glitch" { "after the gap, host keeps commanding" } else { "RUN removed, host keeps commanding" }, x);
    r.run = true; let x = r.go(20_000, Some(go(0.05)))?; r.say("RUN present, host keeps commanding", x);
    let x = r.go(20_000, Some(halt()))?; r.say("host sends stop", x);
    let x = r.go(25_000, Some(go(0.05)))?; r.say("host commands again", x);
    Ok(())
}
