//! One moteus image on the maker's processor model, as a drive of ../core.py. SPDX-License-Identifier: Apache-2.0
//! Grown from ../../openstack/twin/chip/src/main.rs. Arguments: image, board. Then lines on stdin; every "run" gets one line back.
//!   plant NAME VALUE | conf NAME VALUE | wires | place Q LOAD_NM | go SETTLE_STEPS          before the start
//!   run UNTIL_US Q QD BRANCH_V BRAKE_NM LEAD RESET STOP_OPEN [US:ID:DATA ...]
//!   hang | main | main ok | masked | enc ok|freeze|slip TURNS | current PHASE COUNTS|ok | wrong SHARE|ok | memory OLD NEW | cycles
use moteus_emulator::{machine::Stuck, soc::{Board, CanFrame, EncoderFault}, Machine};
use std::io::{BufRead, Write};
type Res<T> = Result<T, String>;
const HZ: f64 = 170.0;                                                       // core clock cycles in a microsecond
const HEALTH: (u32, u32) = (0x4800_0400, 3);                                 // AUX1 E and D: ../../studies/faultwire/wire.rs
const STOP: (u32, u32) = (0x4800_0000, 15);
fn hex(s: &str) -> Vec<u8> { (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect() }
fn num(s: &str) -> Res<f64> { s.parse().map_err(|_| format!("not a number: {s}")) }

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().collect();
    let mut m = Machine::new(&std::fs::read(&a[1]).map_err(|e| e.to_string())?, Board::from_name(&a[2]).ok_or("board")?)?;
    m.run_isrs(100, 50_000_000)?;
    let (mut confs, mut plant, mut wires, mut place) = (Vec::<(String, String)>::new(), Vec::<(String, f64)>::new(), false, (0.0, 0.0));
    let mut length = 0u64;                                                    // clock cycles of a control period, kept because a restart clears the timer
    let (mut t0, mut live, mut edge, mut held, mut gone) = (0f64, false, -1f64, false, false);
    for l in std::io::stdin().lock().lines() {
        let l = l.map_err(|e| e.to_string())?;
        let w: Vec<&str> = l.split(' ').collect();
        match w[0] {
            "conf" => confs.push((w[1].into(), w[2].into())),
            "plant" => plant.push((w[1].into(), num(w[2])?)),
            "wires" => wires = true,
            "place" => place = (num(w[1])?, num(w[2])?),
            "go" => {
                // The rate first: attach_motor and everything after it uses the new period.
                for (k, v) in confs.iter().filter(|c| c.0 == "servo.pwm_rate_hz") { m.command(&format!("conf set {k} {v}"))?; }
                m.attach_motor()?;
                {
                    let mut s = m.soc.borrow_mut();
                    s.adc_values.insert((0x5000_0500, 0xff), 862);            // switch sensor at 30 C, see ../../emulator/README.md section 9
                    if wires { s.wd.watch_pin = Some(HEALTH); s.wd.held = vec![(STOP, false)]; }
                    let v = { let x = s.motor().unwrap(); for (k, y) in &plant { if k == "v" { x.branch_v = *y; x.cap_v = *y; } else { x.set(k, *y)?; } } x.place(place.0, place.1); x.brake = 1e3; x.cap_v };
                    s.set_bus_voltage(v as f32);
                }
                for (k, v) in confs.iter().filter(|c| c.0 != "servo.pwm_rate_hz") { m.command(&format!("conf set {k} {v}"))?; }
                m.use_handlers();
                m.run_isrs(num(w[1])? as usize, 50_000_000_000)?;
                let n = m.soc.borrow_mut().motor().unwrap().sums.steps;
                while m.soc.borrow_mut().motor().unwrap().sums.steps == n { m.step()?; }
                // Time zero lies half a PWM period after a motor step, so that a 50 us exchange holds exactly one.
                let c = m.cpu.cycle_count; let period = { let s = m.soc.borrow(); u64::from(s.peek(s.pwm_timer().unwrap() + 0x2c)) * 2 }; length = period;
                while m.cpu.cycle_count < c + period / 2 { m.step()?; }
                let mut s = m.soc.borrow_mut();
                s.can_tx.clear(); s.can_tx_log.clear(); s.wd.pin_log.clear();
                let x = s.motor().unwrap(); x.t = 0.0; x.at = 0.0; x.sums = Default::default(); x.peak = 0.0;
                t0 = m.cpu.cycle_count as f64; live = true;
                println!("ready {}", period as f64 / HZ);
            }
            "hang" => m.jump_nowhere(),
            // The main loop spins at the instruction it is at; interrupts go on. Wait until the program is in it.
            "main" => if w.len() > 1 { m.stuck = Stuck::No; } else { while m.cpu.psr.value & 0x1ff != 0 { m.step()?; } m.stuck = Stuck::Main; },
            // The same with interrupts masked: nothing runs any more, not even the control step.
            "masked" => { while m.cpu.psr.value & 0x1ff != 0 { m.step()?; } m.stuck = Stuck::MainMasked; },
            "wrong" => m.soc.borrow_mut().motor().unwrap().wrong = if w[1] == "ok" { None } else { Some(num(w[1])?) },
            // Every number OLD in the program's memory becomes NEW: what a stray write could do to one setting. Answers how many there were.
            "memory" => {
                use zmu_cortex_m::bus::Bus; let (old, new) = ((num(w[1])? as f32).to_bits(), (num(w[2])? as f32).to_bits()); let mut n = 0;
                while m.cpu.psr.value & 0x1ff != 0 { m.step()?; }
                for a in (0x2000_0000..0x2002_0000u32).step_by(4) { if m.cpu.read32(a) == Ok(old) { m.cpu.write32(a, new).map_err(|e| e.to_string())?; n += 1; } }
                println!("changed {n}");
            }
            // Clock cycles of every control step since the last question: how many, middle, 99 of 100, longest. Then the length of a period.
            "cycles" => {
                let mut v: Vec<u64> = m.isr_samples.iter().map(|s| s.cycles).collect(); v.sort_unstable(); let at = |q: f64| v.get(((v.len().max(1) - 1) as f64 * q) as usize).copied().unwrap_or(0);
                println!("cycles {} {} {} {} {length}", v.len(), at(0.5), at(0.99), at(1.0)); m.isr_samples.clear();
            }
            "enc" => {
                let mut s = m.soc.borrow_mut();
                s.inject.encoder = match w[1] { "freeze" => EncoderFault::Frozen((s.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff), "slip" => EncoderFault::Offset(num(w[2])?), _ => EncoderFault::Healthy };
            }
            "current" => m.soc.borrow_mut().inject.current_counts[num(w[1])? as usize] = if w[2] == "ok" { None } else { Some(num(w[2])? as u32) },
            "run" if live => {
                let until = num(w[1])?; let reset = w[7] == "1" || num(w[4])? < 8.0;      // under 8 V on the branch the processor is taken as dead: ASSUMED
                {
                    let mut s = m.soc.borrow_mut();
                    if wires { s.wd.held = vec![(STOP, w[8] == "1")]; }
                    let now = (s.cycles.max(m.cpu.cycle_count) as f64 - t0) / HZ * 1e-6;
                    let v = { let x = s.motor().unwrap(); x.q = num(w[2])?; x.qd = num(w[3])?; x.at = x.t.max(now.min(x.t)); x.branch_v = num(w[4])?; x.brake = num(w[5])?; x.connected = w[6] == "1"; x.cap_v };
                    s.set_bus_voltage(v as f32);
                }
                if reset {
                    held = true; gone = true;
                    let mut s = m.soc.borrow_mut(); s.can_tx.clear(); s.can_tx_log.clear();
                    let x = s.motor().unwrap(); let dt = until * 1e-6 - x.t; if dt > 0.0 { x.step_hiz(dt as f32); }
                    t0 = m.cpu.cycle_count as f64 - until * HZ;                 // the processor stands still
                } else {
                    if held { m.system_reset("reset lead")?; held = false; }
                    let at = |us: f64| (t0 + us * HZ) as u64;
                    for f in &w[9..] {
                        let v: Vec<&str> = f.split(':').collect(); let due = at(num(v[0])?);
                        while m.cpu.cycle_count < due { m.step()?; }
                        let id = u32::from_str_radix(v[1], 16).unwrap(); m.soc.borrow_mut().can_send(CanFrame { id, extended: id > 0x7ff, data: hex(v[2]) });
                    }
                    let end = at(until); while m.cpu.cycle_count < end { m.step()?; }
                }
                let resets = m.resets.len(); let mut s = m.soc.borrow_mut(); let on = !held && s.gate_on();
                if let Some(e) = s.wd.pin_log.last() { if resets == 0 { edge = (e.0 as f64 - t0) / HZ; } }     // a chip that resets lets the pin go, which is no pulse
                s.wd.pin_log.clear();
                let x = s.motor().unwrap(); let (u, k) = (x.sums, x.stored()); x.sums.gear = 0.0; x.sums.amps = 0.0;
                let mut r = format!("{:.12e} {:.12e} {edge:.3} {} {resets} {} {} {} {} {} {} {}", u.gear, u.amps, u8::from(on), u8::from(gone), x.th, x.w, x.iq, x.state().torque_nm, x.cap_v, x.peak);
                for e in u.e.iter().chain(&k) { r += &format!(" {e:.12e}"); }
                r += " |";
                for (f, t) in s.can_tx.iter().zip(&s.can_tx_log) { r += &format!(" {:.1}:{:x}:", (*t as f64 - t0) / HZ, f.id); for b in &f.data { r += &format!("{b:02x}"); } }
                s.can_tx.clear(); s.can_tx_log.clear();
                println!("{r}");
            }
            other => return Err(format!("unknown line {other}")),
        }
        std::io::stdout().flush().unwrap();
    }
    Ok(())
}
