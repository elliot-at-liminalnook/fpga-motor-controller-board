// ---------------------------------------------------------------------------
// The current check. SPDX-License-Identifier: Apache-2.0
//
//   current ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]
//
// Environment: WIRES=0 leaves the two wires out (needed for images without them), RATIO=1.5 and STEPS=2 set the check (no RATIO: it is
// not touched, as for stock firmware), MAX_A sets servo.max_current_A, GAIN sets drv8323_conf.csa_gain,
// LOOP_HZ the current loop, LIMITS=1 the maker's own position and speed error limits.

const SCALE_BASE: f32 = 3.3 / 4096.0;

fn env(name: &str) -> Option<String> { std::env::var(name).ok().filter(|v| !v.is_empty()) }

fn switch_on(b: &mut Bench) -> Res<()> {
    if let Some(g) = env("GAIN") {
        b.conf("drv8323_conf.csa_gain", &g)?;
        b.m.attach_motor()?;
    }
    if let Some(v) = env("MAX_A") { b.conf("servo.max_current_A", &v)?; }
    // Follow a torque step as fast as the maker's tool sets it at most.
    if let Some(v) = env("LOOP_HZ") { b.conf("servo.pid_dq_hz", &v)?; }
    // The maker's own error checks, as ../faultwire's `limits set`.
    if env("LIMITS").is_some() {
        b.conf("servo.fault_position_error", "0.05")?;
        b.conf("servo.fault_velocity_error", "20")?;
    }
    if let Some(v) = env("RATIO") {
        b.conf("ext_current.ratio", &v)?;
        b.conf("ext_current.steps", &env("STEPS").unwrap_or("2".into()))?;
    }
    Ok(())
}

struct Memory { scale: Vec<u32>, status: u32, check: Option<u32>, limit_codes: u32 }

impl Bench {
    fn word(&mut self, a: u32) -> u32 { use zmu_cortex_m::bus::Bus; self.m.cpu.read32(a).unwrap_or(0) }
    fn put(&mut self, a: u32, v: u32) -> Res<()> { use zmu_cortex_m::bus::Bus; self.m.cpu.write32(a, v).map_err(|e| e.to_string()) }

    /// Addresses found by their contents, as a debugger with symbols would give them.
    fn find(&mut self) -> Res<Memory> {
        let shunt = self.m.config("servo.current_sense_ohm")?;
        let gain = self.m.config("drv8323_conf.csa_gain")?;
        let scale = SCALE_BASE / (shunt * gain);
        // Three readings nobody else has, for a few steps, make the status structure recognisable.
        let marks = [2051u32, 2047, 2045];
        for i in 0..3 { self.m.soc.borrow_mut().inject.current_counts[i] = Some(marks[i]); }
        self.isrs(3)?;
        while self.m.cpu.psr.value & 0x1ff != 0 { self.m.step()?; }
        let words: Vec<u32> = (0x2000_0000..0x2002_0000u32).step_by(4).map(|a| self.word(a)).collect();
        for i in 0..3 { self.m.soc.borrow_mut().inject.current_counts[i] = None; }
        let half = |k: usize| if k % 2 == 0 { words[k / 2] & 0xffff } else { words[k / 2] >> 16 };
        let status: Vec<usize> = (0..2 * words.len() - 9).filter(|&k| {
            let mut v = [half(k), half(k + 1), half(k + 2)];
            v.sort();
            v == [2045, 2047, 2051] && (6..9).all(|i| (half(k + i) as i32 - 2048).abs() <= 200)
        }).collect();
        if status.len() != 1 { return Err(format!("{} candidates for the status structure", status.len())); }
        let found: Vec<u32> = (0..words.len()).filter(|&i| (f32::from_bits(words[i]) / scale - 1.0).abs() < 1e-5).map(|i| 0x2000_0000 + 4 * i as u32).collect();
        if found.is_empty() { return Err("the current scale was not found".into()); }
        let (mut check, mut limit_codes) = (None, 0);
        if let Some(r) = env("RATIO").and_then(|v| v.parse::<f32>().ok()).filter(|r| *r > 0.0) {
            let max = self.m.config("servo.max_current_A")?;
            limit_codes = (r * max / scale).min(1737.0) as u32;
            // zero_[3], limit_, steps_, seal_
            let zero = [half(status[0] + 6), half(status[0] + 7), half(status[0] + 8)];
            let at: Vec<usize> = (0..words.len() - 5).filter(|&i| {
                (0..3).all(|j| words[i + j] == zero[j]) && words[i + 3] == limit_codes && words[i + 5] == words[i..i + 5].iter().fold(0u32, |a, b| a.wrapping_add(*b))
            }).collect();
            if at.len() != 1 { return Err(format!("{} candidates for the check, limit {limit_codes}", at.len())); }
            check = Some(0x2000_0000 + 4 * at[0] as u32);
        }
        Ok(Memory { scale: found, status: 0x2000_0000 + 2 * status[0] as u32, check, limit_codes })
    }

    fn put16(&mut self, a: u32, v: u32) -> Res<()> {
        let (base, shift) = (a & !3, 8 * (a & 2));
        let w = self.word(base) & !(0xffff << shift) | (v & 0xffff) << shift;
        self.put(base, w)
    }

    /// One planted fault. Several can be joined with '+'.
    fn plant(&mut self, name: &str, mem: &Memory) -> Res<()> {
        let last: Vec<u32> = { let w0 = self.word(mem.status & !3); let w1 = self.word((mem.status & !3) + 4);
            let h = if mem.status & 2 == 0 { [w0 & 0xffff, w0 >> 16, w1 & 0xffff] } else { [w0 >> 16, w1 & 0xffff, w1 >> 16] }; h.to_vec() };
        match name {
            "nothing" => {}
            "full voltage" => self.m.soc.borrow_mut().wd.wild = 0.95,
            "full voltage reversed" => self.m.soc.borrow_mut().wd.wild = -0.95,
            "half voltage reversed" => self.m.soc.borrow_mut().wd.wild = -0.475,
            "driver ignores off" => self.m.soc.borrow_mut().wd.ignores_off = true,
            "bridge dead" => self.m.soc.borrow_mut().inject.gate_outputs_dead = true,
            // One current channel, or all.
            "channel A dead" => self.m.soc.borrow_mut().wd.channel_gain[0] = 0.0,
            "channel B dead" => self.m.soc.borrow_mut().wd.channel_gain[1] = 0.0,
            "channel C dead" => self.m.soc.borrow_mut().wd.channel_gain[2] = 0.0,
            "two channels dead" => { let mut s = self.m.soc.borrow_mut(); s.wd.channel_gain[0] = 0.0; s.wd.channel_gain[1] = 0.0; }
            "all channels dead" => self.m.soc.borrow_mut().wd.channel_gain = [0.0; 3],
            "channel A stuck at its last reading" => self.m.soc.borrow_mut().inject.current_counts[0] = Some(last[0]),
            "all stuck at their last readings" => for i in 0..3 { self.m.soc.borrow_mut().inject.current_counts[i] = Some(last[i]); },
            "channel A stuck at the top" => self.m.soc.borrow_mut().inject.current_counts[0] = Some(4095),
            "channel A wrong sign" => self.m.soc.borrow_mut().wd.channel_gain[0] = -1.0,
            "all wrong sign" => self.m.soc.borrow_mut().wd.channel_gain = [-1.0; 3],
            "all read half" => self.m.soc.borrow_mut().wd.channel_gain = [0.5; 3],
            "all read a tenth" => self.m.soc.borrow_mut().wd.channel_gain = [0.1; 3],
            "channel A shifted by a quarter of the limit" => self.m.soc.borrow_mut().wd.channel_offset[0] = 0.25 * mem.limit_codes.max(400) as f32,
            "channel A shifted by more than the limit" => self.m.soc.borrow_mut().wd.channel_offset[0] = 1.2 * mem.limit_codes.max(1200) as f32,
            // The program's own numbers.
            "scale in memory 0" => for a in mem.scale.clone() { self.put(a, 0)?; },
            "scale in memory negative" => for a in mem.scale.clone() { let v = self.word(a); self.put(a, v ^ 0x8000_0000)?; },
            "scale in memory a tenth" => for a in mem.scale.clone() { let v = f32::from_bits(self.word(a)); self.put(a, (0.1 * v).to_bits())?; },
            "zero point in memory wrong" => self.put16(mem.status + 12, 2048 + 900)?,
            "current limit in memory 100 times higher" => {
                let v = self.m.config("servo.max_current_A")?;
                while self.m.cpu.psr.value & 0x1ff != 0 { self.m.step()?; }
                let mut n = 0;
                for a in (0x2000_0000..0x2002_0000u32).step_by(4) { if self.word(a) == v.to_bits() { self.put(a, (100.0 * v).to_bits())?; n += 1; } }
                if n == 0 { return Err("the current limit was not found".into()); }
            }
            "position gain wrong sign" => self.flip_gain()?,
            "one number of the check wrong" => { let c = mem.check.ok_or("no check")?; let v = self.word(c + 12); self.put(c + 12, v ^ (1 << 13))?; }
            "two numbers of the check wrong, sum right" => { let c = mem.check.ok_or("no check")?; let (s, k) = (self.word(c + 12), self.word(c + 20)); self.put(c + 12, s.wrapping_add(1 << 20))?; self.put(c + 20, k.wrapping_add(1 << 20))?; }
            "step count of the check wrong" => { let c = mem.check.ok_or("no check")?; let v = self.word(c + 16); self.put(c + 16, v ^ (1 << 20))?; }
            "angle sensor slips half a magnet pair" => self.m.soc.borrow_mut().inject.encoder = EncoderFault::Offset(0.5 / f64::from(Motor::params().pole_pairs)),
            other => return Err(format!("unknown fault {other}")),
        }
        Ok(())
    }

    /// fault NAME[+NAME] SPIN LOAD_NM SECONDS FIRST_SEED COUNT
    fn fault(elf: &str, board: Board, pwm: u32, name: &str, spin: f32, load: f32, seconds: f64, seed: u64) -> Res<()> {
        let (mut b, mut r) = Self::commanded(elf, board, pwm, spin, load, seed)?;
        let mem = b.find()?;
        b.host(0.02, spin)?;
        let period = f64::from(b.period_cycles()) / HZ;
        b.seconds(period * r.next())?;
        if name.contains("memory") || name.contains("the check") || name.contains("gain") { while b.m.cpu.psr.value & 0x1ff != 0 { b.m.step()?; } }
        b.start_log();
        for n in name.split('+') { b.plant(n, &mem)?; }
        let at = b.m.cpu.cycle_count;
        b.host(seconds, spin)?;
        let us = |c: u64| js((c as f64 - at as f64) / HZ * 1e6);
        let off = b.m.soc.borrow().wd.gate_log.iter().find(|g| g.0 >= at && !g.1).map(|g| g.0);
        let again = off.and_then(|o| b.m.soc.borrow().wd.gate_log.iter().find(|g| g.0 > o && g.1).map(|g| g.0));
        let wire = if env("WIRES").as_deref() == Some("0") { "null".into() } else { b.wire(at) };
        let log = b.take_log();
        let (first, last) = (log.first().map_or(0.0, |p| p.position_rev), log.last().copied());
        let top = log.iter().map(peak).fold(0.0, f64::max);
        // The first period in which the true current passed the check's limit, and the current when the transistors went off.
        let scale = f64::from(mem_scale(&mut b)?);
        let limit = f64::from(mem.limit_codes) * scale;
        let passed = log.iter().find(|p| limit > 0.0 && peak(p) > limit).map(|p| p.cycle);
        let at_off = off.and_then(|o| log.iter().filter(|p| p.cycle <= o).last().map(peak));
        let (mode, code) = b.calm_status()?;
        println!("{{\"kind\":\"fault\",\"board\":\"{}\",\"case\":\"{name}\",\"seed\":{seed},\"spin\":{spin},\"load\":{load},\"period_us\":{},\"limit_A\":{},\"off_us\":{},\"on_again_us\":{},\"passed_limit_us\":{},\"peak_A\":{},\"A_at_off\":{},\"moved_rev\":{},\"end_rev_s\":{},\"seconds\":{seconds},\"mode\":{mode},\"fault\":{code},\"wire\":{wire}}}",
            board.name(), js(period * 1e6), js(limit), off.map_or("null".into(), us), again.map_or("null".into(), us), passed.map_or("null".into(), us), js(top), at_off.map_or("null".into(), js),
            js(last.map_or(0.0, |p| f64::from(p.position_rev - first))), js(last.map_or(0.0, |p| f64::from(p.velocity_rev_s))));
        Ok(())
    }

    /// Hard but healthy work: does the check stop it, and how near does it come?
    fn healthy(elf: &str, board: Board, pwm: u32, name: &str, seed: u64) -> Res<()> {
        let max = env("MAX_A").and_then(|v| v.parse::<f32>().ok()).ok_or("MAX_A is needed")?;
        let kt = 8.3 / Motor::params().kv;
        let bus = b_volts();
        let (mut b, mut r) = Self::commanded(elf, board, pwm, 0.0, 0.0, seed)?;
        let scale = f64::from(mem_scale(&mut b)?);
        {
            let mut s = b.m.soc.borrow_mut();
            s.inject.seed.set(0x1234_5678_9abc_def1 ^ (seed + 7).wrapping_mul(0x9e37_79b9_7f4a_7c15));
            if let Some(v) = env("NOISE") { s.inject.current_noise = v.parse().map_err(|_| "NOISE")?; }
            if let Some(v) = env("SLOW") { s.wd.slow_codes = v.parse().map_err(|_| "SLOW")?; }
        }
        let clear = |b: &mut Bench| { b.m.soc.borrow_mut().wd.gate_log.clear(); b.start_log(); };
        clear(&mut b);
        let push = |b: &mut Bench, amps: f32, s: f64| -> Res<()> {
            let end = b.m.cpu.cycle_count + (s * HZ) as u64;
            while b.m.cpu.cycle_count < end { b.send(can_frame(true, position_frame(f32::NAN, 0.0, amps * kt, 0.0, 0.0))); b.step_to(end.min(b.m.cpu.cycle_count + 170_000))?; }
            Ok(())
        };
        match name {
            "torque steps between both limits" => for k in 0..40 { push(&mut b, if k % 2 == 0 { 3.0 * max } else { -3.0 * max }, 0.001 + 0.002 * r.next())?; },
            "same, supply at 10 V" => { b.m.soc.borrow_mut().set_bus_voltage(10.0); for k in 0..40 { push(&mut b, if k % 2 == 0 { 3.0 * max } else { -3.0 * max }, 0.001 + 0.002 * r.next())?; } }
            "supply jumps between 10 and 40 V at full torque" => for k in 0..20 {
                b.m.soc.borrow_mut().set_bus_voltage(if k % 2 == 0 { 40.0 } else { 10.0 }); let s = if k % 4 < 2 { 1.0 } else { -1.0 }; push(&mut b, s * 3.0 * max, 0.002 + 0.002 * r.next())?; },
            "full torque up to the highest speed" => { push(&mut b, 3.0 * max, 0.12)?; push(&mut b, -3.0 * max, 0.04)?; }
            "field weakening, there and back" => {
                b.m.command("d stop")?; b.isrs(200)?; b.field_weakening_on()?; b.enter_position("d pos nan 0 nan")?; clear(&mut b);
                b.conf("servo.default_timeout_s", "nan")?;
                b.m.command("d pos nan 140 nan a6000")?; b.seconds(0.06)?; b.m.command("d pos nan -140 nan a6000")?; b.seconds(0.08)?;
            }
            "load torque hits, position held" => for _ in 0..12 { b.set_load((max * kt) * (2.0 * r.next() as f32 - 1.0)); b.host(0.004, 0.0)?; },
            "set-up: resistance, inductance, turning field" => {
                // lib/python/moteus/moteus_tool.py: rising d-axis voltages, a square wave for inductance, then a slow turning field.
                b.m.command("d stop")?; b.isrs(200)?; let v = 0.047 * 0.8 * max;
                for k in 1..=4 { b.m.command(&format!("d pwm 0 {}", v * k as f32 / 4.0))?; b.seconds(0.01)?; }
                b.m.command("d stop")?; b.seconds(0.004)?;
                for n in [32, 16, 8] { b.m.command(&format!("d ind {} {n}", 0.3 * max * 28.6e-6 / (n as f32 * b.period_cycles() as f32 / 170e6)))?; b.seconds(0.02)?; }
                b.m.command("d stop")?; b.seconds(0.004)?; b.m.command(&format!("d pwm 0 {v} 12"))?; b.seconds(0.05)?;
            }
            "limit lowered to a third under load" => {
                push(&mut b, 0.9 * max, 0.004)?; b.set_load(-0.85 * max * kt); push(&mut b, 0.9 * max, 0.002)?;
                b.m.send_line(&format!("conf set servo.max_current_A {}", max / 3.0))?; push(&mut b, 0.9 * max, 0.02)?;
            }
            "settings written while moving" => { b.conf("ext_current.steps", "2").ok(); b.conf("servo.pid_dq_hz", "400")?; b.host(0.01, 2.0)?; b.conf("servo.max_position_slip", "nan")?; b.host(0.01, 2.0)?; }
            other => return Err(format!("unknown work {other}")),
        }
        let off = b.m.soc.borrow().wd.gate_log.iter().any(|g| !g.1);
        let log = b.take_log();
        let two = |x: &[PwmPeriod]| x.windows(2).map(|w| (0..3).map(|i| f64::from(w[0].current[i].abs().min(w[1].current[i].abs()))).fold(0.0, f64::max)).fold(0.0, f64::max);
        let (mode, code) = b.calm_status()?;
        println!("{{\"kind\":\"healthy\",\"board\":\"{}\",\"case\":\"{name}\",\"seed\":{seed},\"max_A\":{max},\"volts_at_start\":{bus},\"peak_A\":{},\"two_in_a_row_A\":{},\"share_of_max\":{},\"top_rev_s\":{},\"seconds\":{},\"went_off\":{off},\"mode\":{mode},\"fault\":{code},\"A_per_code\":{}}}",
            board.name(), js(log.iter().map(peak).fold(0.0, f64::max)), js(two(&log)), js(two(&log) / f64::from(max)), js(log.iter().map(|p| f64::from(p.velocity_rev_s.abs())).fold(0.0, f64::max)), js(log.len() as f64 * f64::from(b.period_cycles()) / HZ), js(scale));
        Ok(())
    }

    /// From a stop: does the latch hold against a host that goes on commanding, and does a stop release it?
    fn latch(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let (mut b, _) = Self::commanded(elf, board, pwm, 0.0, 0.0, 5)?;
        b.m.soc.borrow_mut().wd.wild = 0.95;
        b.host(0.01, 0.0)?;
        b.m.soc.borrow_mut().wd.wild = 0.0;
        let first = b.calm_status()?;
        b.host(0.1, 0.0)?;
        let held = b.calm_status()?;
        let on = b.m.soc.borrow().gate_on();
        b.send(can_frame(true, STOP[..3].to_vec()));
        b.seconds(0.005)?;
        b.host(0.06, 0.0)?;
        let again = b.calm_status()?;
        println!("{{\"kind\":\"latch\",\"board\":\"{}\",\"after\":[{},{}],\"after_100_ms_of_commands\":[{},{}],\"gates_on\":{on},\"after_a_stop\":[{},{}]}}", board.name(), first.0, first.1, held.0, held.1, again.0, again.1);
        Ok(())
    }
}

fn b_volts() -> f32 { 24.0 }

fn mem_scale(b: &mut Bench) -> Res<f32> { Ok(SCALE_BASE / (b.m.config("servo.current_sense_ohm")? * b.m.config("drv8323_conf.csa_gain")?)) }

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.len() < 5 { return Err("usage: current ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]".into()); }
    let (elf, board) = (a[0].as_str(), Board::from_name(&a[1]).ok_or("unknown board")?);
    let pwm: u32 = a[2].parse().map_err(|e| format!("{e}"))?;
    let num = |i: usize| a.get(i).and_then(|x| x.parse::<f64>().ok()).ok_or("a number is missing".to_string());
    let text = |i: usize| a.get(i).map(|s| s.as_str()).ok_or("an argument is missing".to_string());
    match a[4].as_str() {
        "fault" => { for s in num(9)? as u64..(num(9)? + num(10)?) as u64 { Bench::fault(elf, board, pwm, text(5)?, num(6)? as f32, num(7)? as f32, num(8)?, s)?; } Ok(()) }
        "healthy" => { for s in num(6)? as u64..(num(6)? + num(7)?) as u64 { Bench::healthy(elf, board, pwm, text(5)?, s)?; } Ok(()) }
        "latch" => Bench::latch(elf, board, pwm),
        _ => wire_main(),
    }
}
