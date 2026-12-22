//! The real moteus firmware, reset while it is driving a motor. JSON lines.
//! SPDX-License-Identifier: Apache-2.0
//!
//!   reset ELF BOARD SCENARIO
//!
//! Vendor code executed: the firmware. Vendor model: processor, motor (mj5208).
//! Ours: what the reset pin does to the outputs (see prepare.py).

use moteus_emulator::motor::Motor;
use moteus_emulator::soc::CanFrame;
use moteus_emulator::{Board, Machine};

type Res<T> = Result<T, String>;
const HZ: f64 = 170e6;
const MS: u64 = 170_000;
const US: u64 = 170;
const RCC_CFGR: u32 = 0x4002_1008;
/// FDCAN2, which c1, n1 and x1 use (PB5, PB6).
const FDCAN_CCCR: u32 = 0x4000_6818;
const FLASH_ACR: u32 = 0x4002_2000;

/// Position mode with position, velocity, feedforward, kp and kd scale, plus a
/// query of mode, position, velocity, torque as floats and fault (registers.md).
fn command(pos: f32) -> Vec<u8> {
    let mut d = vec![0x01, 0x00, 10, 0x0c, 5, 0x20];
    for x in [pos, 0.0, 0.0, 1.0, 1.0] {
        d.extend(x.to_le_bytes());
    }
    d.extend(query());
    d
}
fn query() -> Vec<u8> {
    vec![0x1c, 0x04, 0x00, 0x11, 0x0f]
}
fn frame(mut data: Vec<u8>) -> CanFrame {
    let size = [8, 12, 16, 20, 24, 32, 48, 64].into_iter().find(|&l| l >= data.len()).unwrap();
    data.resize(size, 0x50);
    CanFrame { id: 0x8001, extended: true, data }
}

#[derive(Clone, Copy, PartialEq)]
enum Host {
    Silent,
    Ask,
    /// Keeps sending the position it wanted before the reset.
    Same(f32),
}

#[derive(Default, Debug)]
struct Boot {
    clock: Option<u64>,
    enable_first: Option<u64>,
    enable_low: Option<u64>,
    can: Option<u64>,
    reply: Option<u64>,
    first: Option<[f32; 4]>,
    first_fault: Option<i8>,
    drive: Option<u64>,
    /// Instructions during which an enabled driver that is not yet in three-input
    /// mode saw any input high. In that mode all-off alone does not mean off.
    danger: u64,
    replies: usize,
    last: Option<[f32; 4]>,
}

fn floats(d: &[u8]) -> Option<([f32; 4], i8)> {
    // Reply: 0x2c count 0x00, four floats, then 0x21 0x0f fault.
    if d.len() < 22 || d[0] != 0x2c {
        return None;
    }
    let f = |i: usize| f32::from_le_bytes(d[3 + 4 * i..7 + 4 * i].try_into().unwrap());
    Some(([f(0), f(1), f(2), f(3)], d[21] as i8))
}

struct Rig {
    m: Machine,
    board: Board,
    /// Planted fault: pretend the driver never leaves six-input mode.
    planted: bool,
}

impl Rig {
    fn new(elf: &str, board: Board) -> Res<Self> {
        let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
        let mut m = Machine::new(&image, board)?;
        m.run_isrs(100, 50_000_000)?;
        m.attach_motor()?;
        m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // 30 C, as emulator/README.md
        let p = Motor::params();
        for (k, v) in [
            ("motor.poles", (2 * p.pole_pairs) as f32),
            ("motor.resistance_ohm", p.resistance_ohm),
            ("motor.inductance_d_H", p.inductance_h),
            ("motor.inductance_q_H", p.inductance_h),
            ("motor.Kv", p.kv),
            ("servopos.position_min", f32::NAN),
            ("servopos.position_max", f32::NAN),
        ] {
            m.command(&format!("conf set {k} {v}").replace("NaN", "nan"))?;
        }
        m.watch_flash = true;
        m.command("conf write")?;
        m.watch_flash = false;
        Ok(Self { m, board, planted: false })
    }

    fn state(&self) -> (f64, f64, f64) {
        let mut soc = self.m.soc.borrow_mut();
        let s = soc.motor().unwrap().state();
        (s.position_rev as f64, s.velocity_rev_s as f64,
         s.current_a.abs().max(s.current_b.abs()).max(s.current_c.abs()) as f64)
    }

    /// Run with a host sending every millisecond.
    fn drive(&mut self, ms: u64, pos: f32) -> Res<f64> {
        let end = self.m.cpu.cycle_count + ms * MS;
        let mut next = self.m.cpu.cycle_count;
        let mut peak = 0f64;
        while self.m.cpu.cycle_count < end {
            if self.m.cpu.cycle_count >= next {
                next += MS;
                self.m.soc.borrow_mut().can_send(frame(command(pos)));
                self.m.soc.borrow_mut().can_tx.clear();
                peak = peak.max(self.state().2);
            }
            self.m.step()?;
        }
        Ok(peak)
    }

    /// The processor stops. Its timers do not.
    fn freeze(&mut self, us: u64) {
        for _ in 0..us * US / 100 {
            self.m.cpu.cycle_count += 100;
            let mut soc = self.m.soc.borrow_mut();
            soc.cycles = self.m.cpu.cycle_count;
            soc.tick();
        }
    }

    fn hold(&mut self, us: u64) -> Res<()> {
        self.m.system_reset()?;
        for _ in 0..us / 10 {
            self.m.soc.borrow_mut().coast(10 * US);
        }
        self.m.cpu.cycle_count = self.m.soc.borrow().cycles;
        Ok(())
    }

    /// From the reset pin being let go, with the host doing the same thing every
    /// millisecond throughout.
    fn boot(&mut self, ms: u64, host: Host, trace: &mut Vec<(f64, f64, f64, f64)>) -> Res<Boot> {
        let mut b = Boot::default();
        let t0 = self.m.cpu.cycle_count;
        let (mut next, mut low_since, mut coasted) = (t0 + 300 * US, Some(t0), t0);
        let mut slept = true;
        while self.m.cpu.cycle_count < t0 + ms * MS {
            let now = self.m.cpu.cycle_count;
            if now >= next {
                next += MS;
                let (p, v, i) = self.state();
                trace.push(((now - t0) as f64 / HZ, p, v, i));
                let mut soc = self.m.soc.borrow_mut();
                for f in std::mem::take(&mut soc.can_tx) {
                    if let Some((x, fault)) = floats(&f.data) {
                        b.replies += 1;
                        b.last = Some(x);
                        if b.first.is_none() {
                            b.first = Some(x);
                            b.first_fault = Some(fault);
                            b.reply = soc.can_tx_log.first().map(|t| t - t0);
                        }
                    }
                }
                // A frame sent to a controller that is not listening is lost.
                if b.can.is_some() {
                    match host {
                        Host::Silent => {}
                        Host::Ask => soc.can_send(frame(query())),
                        Host::Same(p) => soc.can_send(frame(command(p))),
                    }
                }
            }
            self.m.step()?;
            let now = self.m.cpu.cycle_count;
            let mut soc = self.m.soc.borrow_mut();
            let (en, go, pwm, mode) = soc.bridge();
            if soc.pwm_timer().is_none() && now > coasted + 10 * US {
                // The motor model is otherwise stepped by the PWM timer.
                let c = soc.cycles;
                soc.coast(now - coasted);
                soc.cycles = c;
                coasted = now;
            } else if soc.pwm_timer().is_some() {
                coasted = now;
            }
            if en {
                low_since = None;
                slept = false;
                b.enable_first.get_or_insert(now - t0);
                b.enable_low.get_or_insert(now - t0);
                b.danger += u64::from((pwm || go) && (mode != 1 || self.planted));
                if go && b.drive.is_none() {
                    b.drive = Some(now - t0);
                }
            } else {
                let s = *low_since.get_or_insert(now);
                if !slept && now - s > 40 * US {
                    soc.gate_driver_sleep();
                    slept = true;
                }
            }
            if b.clock.is_none() && soc.peek(RCC_CFGR) & 3 == 3 {
                b.clock = Some(now - t0);
            }
            if b.can.is_none() && soc.peek(FLASH_ACR) != 0 && b.clock.is_some() && soc.peek(FDCAN_CCCR + 0x68) != 0
                && soc.peek(FDCAN_CCCR) & 1 == 0 {
                b.can = Some(now - t0);
            }
        }
        Ok(b)
    }

    fn report(&self, what: &str, before: (f64, f64, f64), b: &Boot, trace: &[(f64, f64, f64, f64)]) {
        // The chip starts on a 16 MHz clock (RM0440 p. 283); the emulator counts
        // every cycle as 1/170 us, so stretch the part before the switch.
        let slow = b.clock.unwrap_or(0) as f64;
        let ms = |c: Option<u64>| c.map_or("null".into(), |c| {
            let c = c as f64;
            format!("{:.4}", (c - slow.min(c) + slow.min(c) * 170.0 / 16.0) / HZ * 1e3)
        });
        let four = |x: Option<[f32; 4]>| x.map_or("null".into(), |x| format!("{:.4?}", x).replace("NaN", "null"));
        let (p, v, i) = self.state();
        let start = trace.first().map_or(p, |t| t.1);
        let peak = |f: fn(&(f64, f64, f64, f64)) -> f64| trace.iter().map(f).fold(0f64, |a, x| a.max(x.abs()));
        let far = trace.iter().map(|t| (t.1 - start).abs()).fold(0f64, f64::max);
        println!(
            "{{\"what\":\"{what}\",\"board\":\"{}\",\"before\":{{\"rev\":{:.4},\"rev_s\":{:.3},\"amp\":{:.3}}},\
             \"clock_ms\":{},\"enable_first_ms\":{},\"can_ms\":{},\"reply_ms\":{},\"first_reply\":{},\"first_fault\":{},\
             \"drive_ms\":{},\"danger_steps\":{},\"replies\":{},\"last_reply\":{},\
             \"after\":{{\"rev\":{p:.4},\"rev_s\":{v:.3},\"amp\":{i:.3}}},\"moved_rev\":{far:.4},\"peak_rev_s\":{:.2},\"peak_amp\":{:.2}}}",
            self.board.name(), before.0, before.1, before.2, ms(b.clock), ms(b.enable_first), ms(b.can), ms(b.reply), four(b.first),
            b.first_fault.map_or("null".into(), |x| x.to_string()), ms(b.drive), b.danger, b.replies, four(b.last),
            peak(|t| t.2), peak(|t| t.3),
        );
    }
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [elf, board, what] = a.as_slice() else { return Err("usage: reset ELF BOARD SCENARIO".into()) };
    let mut r = Rig::new(elf, Board::from_name(board).ok_or("unknown board")?)?;
    // Short runs for the test suite: no walk, and one with a planted fault the danger counter must see.
    if what == "quick" || what == "planted" {
        r.planted = what == "planted";
        r.drive(5, 0.0)?;
        let before = r.state();
        r.hold(1000)?;
        let b = r.boot(42, Host::Same(0.0), &mut Vec::new())?;
        r.report(what, before, &b, &[]);
        return Ok(());
    }
    // Does a lower over-current trip level reach the driver chip, and is it back after a reset?
    if let Some(mv) = what.strip_prefix("trip") {
        let regs = |r: &Rig| { let s = r.m.soc.borrow(); (s.driver_register(4), s.driver_register(5)) };
        r.drive(5, 0.0)?;
        let first = regs(&r);
        r.m.command(&format!("conf set drv8323_conf.vds_lvl_mv {mv}"))?;
        r.m.watch_flash = true;
        r.m.command("conf write")?;
        r.m.watch_flash = false;
        r.drive(5, 0.0)?;
        let set = regs(&r);
        r.hold(1000)?;
        let gone = regs(&r);
        let b = r.boot(42, Host::Same(0.0), &mut Vec::new())?;
        let back = regs(&r);
        println!("{{\"what\":\"{what}\",\"board\":\"{}\",\"default\":[{},{}],\"set\":[{},{}],\"in_reset\":[{},{}],\"after_reset\":[{},{}],\"fault\":{},\"drives\":{}}}",
            r.board.name(), first.0, first.1, set.0, set.1, gone.0, gone.1, back.0, back.1, b.first_fault.map_or("null".into(), |x| x.to_string()), b.drive.is_some());
        return Ok(());
    }
    // Walk to 3.2 turns and hold there with a load, commands and queries at 1 kHz.
    for k in 1..=160 {
        r.drive(1, 0.02 * k as f32)?;
    }
    r.m.soc.borrow_mut().motor().unwrap().load_nm = -0.1;
    r.drive(480, 3.2)?;
    let mut t = Vec::new();
    let before = r.state();
    let (held, host, ms) = match what.as_str() {
        "silent" => (50_000, Host::Silent, 60),
        "ask" => (50_000, Host::Ask, 60),
        "same" => (50_000, Host::Same(3.2), 700),
        "glitch" => (0, Host::Same(3.2), 700),
        "frozen" => (50_000, Host::Silent, 60),
        _ => return Err("scenario: silent ask same glitch frozen".into()),
    };
    // Take the load off so that what moves the rotor afterwards is the drive.
    if what == "frozen" {
        r.freeze(20_000);
        let s = r.state();
        println!("{{\"what\":\"while frozen\",\"board\":\"{}\",\"rev\":{:.4},\"rev_s\":{:.3},\"amp\":{:.3}}}", r.board.name(), s.0, s.1, s.2);
    }
    r.m.soc.borrow_mut().motor().unwrap().load_nm = 0.0;
    r.hold(held)?;
    let b = r.boot(ms, host, &mut t)?;
    r.report(what, before, &b, &t);
    Ok(())
}
