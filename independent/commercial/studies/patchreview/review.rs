// ---------------------------------------------------------------------------
// Hazards of our own firmware additions, shown on the machine code. SPDX-License-Identifier: Apache-2.0
// Added by ./emulate.py to the program of ../faultwire (its own `main` removed).
//
//   review ELF BOARD PWM_HZ CASE

/// Write one 32-bit register, then whatever follows.
fn write_i32(register: u32, value: i32) -> Vec<u8> {
    let mut d = vec![0x09, (register & 0x7f) as u8 | 0x80, (register >> 7) as u8];
    d.extend(value.to_le_bytes());
    d
}

/// A host which sends a position command each millisecond; `lease_ms` 0 leaves the permission out.
/// `unheard`: the longest time a frame lay unread, in cycles.
struct Host { count: i32, hold: f32, unheard: u64 }

impl Bench {
    fn robot(&mut self, h: &mut Host, seconds: f64, lease_ms: i32) -> Res<()> {
        let end = self.m.cpu.cycle_count + (seconds * HZ) as u64;
        let mut sent = self.m.cpu.cycle_count;
        while self.m.cpu.cycle_count < end {
            if self.m.soc.borrow().can_rx_empty() {
                h.unheard = h.unheard.max(self.m.cpu.cycle_count - sent);
                sent = self.m.cpu.cycle_count;
                let mut d = position_frame(h.hold, 0.0, 0.0, 1.0, 1.0);
                if lease_ms > 0 {
                    h.count += 1;
                    d.extend(write_i32(0x180, ((h.count & 0x3fff) + 1) << 16 | lease_ms));
                }
                self.send(can_frame(true, d));
            }
            self.step_to(end.min(self.m.cpu.cycle_count + 170_000))?;
        }
        Ok(())
    }

    /// Level changes of the health wire that a receiver can see, in the last `seconds`.
    /// Only while the pin is an output: an analog pin has its output buffer off (RM0440 9.3.12).
    fn pulses(&self, seconds: f64) -> usize {
        let from = self.m.cpu.cycle_count - (seconds * HZ) as u64;
        let soc = self.m.soc.borrow();
        if soc.peek(HEALTH.0) >> (2 * HEALTH.1) & 3 != 1 { return 0; }
        soc.wd.pin_log.iter().filter(|e| e.0 >= from).count()
    }

    fn moder(&self, pin: (u32, u32)) -> u32 { self.m.soc.borrow().peek(pin.0) >> (2 * pin.1) & 3 }
    fn place(&mut self) -> f64 { f64::from(self.m.soc.borrow_mut().motor().unwrap().state().position_rev) }
    fn gates(&self) -> bool { self.m.soc.borrow().gate_on() }

    fn held(elf: &str, board: Board, pwm: u32, load: f32, lease: bool) -> Res<(Self, Host)> {
        let mut b = Self::new(elf, board, pwm)?;
        if lease { b.conf("ext_reflex.require_lease", "1")?; }
        b.m.command("d pos nan 0 nan")?;
        let mut h = Host { count: 0, hold: f32::NAN, unheard: 0 };
        b.robot(&mut h, 0.05, if lease { 20 } else { 0 })?;
        h.hold = num(&b.servo()?, "position") as f32;
        b.set_load(load);
        b.robot(&mut h, 0.15, if lease { 20 } else { 0 })?;
        Ok((b, h))
    }

    fn say(&mut self, name: &str, what: &str, more: &str) -> Res<()> {
        let pulses = self.pulses(0.02);
        let (mode, fault) = self.calm_status()?;
        let on = self.gates();
        println!("{{\"case\":\"{name}\",\"at\":\"{what}\",\"mode\":{mode},\"fault\":{fault},\"gates_on\":{on},\"health_changes_in_20ms\":{pulses}{more}}}");
        Ok(())
    }

    /// The stop wire, with and without an aux setting changed since the last start.
    fn stop_wire(elf: &str, board: Board, pwm: u32, key: &str) -> Res<()> {
        let name = if key.is_empty() { "stop wire, no change" } else { "stop wire after a setting change" };
        let (mut b, mut h) = Self::held(elf, board, pwm, 0.0, false)?;
        if !key.is_empty() {
            // As a careful owner would: motor off, one setting, motor on again. No save, no restart.
            b.send(can_frame(true, STOP[..3].to_vec()));
            b.seconds(0.05)?;
            b.conf(key, "0")?;
            b.seconds(0.05)?;
        }
        b.robot(&mut h, 0.05, 0)?;
        let m = b.moder(STOP_PIN);
        b.say(name, "before", &format!(",\"stop_pin_mode\":{m}"))?;
        b.hold_stop(true);
        b.robot(&mut h, 0.1, 0)?;
        let m = b.moder(STOP_PIN);
        b.say(name, "100 ms after the stop wire opened", &format!(",\"stop_pin_mode\":{m}"))
    }

    /// Permission runs out while a load hangs on the motor, then comes back.
    fn lease(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let name = "permission runs out under load";
        let (mut b, mut h) = Self::held(elf, board, pwm, 0.1, true)?;
        b.start_log();
        b.robot(&mut h, 0.01, 20)?;
        let log = b.take_log();
        let holding = log.iter().map(peak).fold(0.0, f64::max);
        b.say(name, "holding", &format!(",\"peak_phase_A\":{}", js(holding)))?;
        let start = b.place();
        b.robot(&mut h, 0.05, 0)?;
        let moved = b.place() - start;
        b.say(name, "50 ms after the last permission", &format!(",\"moved_rev\":{}", js(moved)))?;
        b.start_log();
        b.robot(&mut h, 0.03, 20)?;
        let log = b.take_log();
        let peak = log.iter().map(peak).fold(0.0, f64::max);
        b.say(name, "30 ms after permission came back, no stop sent", &format!(",\"peak_phase_A\":{}", js(peak)))
    }

    /// A trip of the velocity limit by a push.
    fn trip(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let name = "reflex trips under load";
        let (mut b, mut h) = Self::held(elf, board, pwm, 0.1, true)?;
        b.conf("ext_reflex.velocity_limit", "0.0001")?;
        let start = b.place();
        // An old number renews nothing after a trip: the same frame again and again.
        for _ in 0..50 { h.count -= 1; b.robot(&mut h, 0.001, 20)?; }
        let moved = b.place() - start;
        b.say(name, "50 ms later", &format!(",\"moved_rev\":{}", js(moved)))
    }

    /// A stop which carries a time on the shared clock, and the clock was never set.
    fn timed_stop(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let name = "stop with a time, no clock";
        let (mut b, _) = Self::held(elf, board, pwm, 0.0, false)?;
        b.conf("servo.default_timeout_s", "10")?;
        b.m.command("d pos nan 0 nan")?;
        b.seconds(0.02)?;
        b.say(name, "before", "")?;
        for _ in 0..20 {
            let mut d = write_i32(0x1d1, 1000);
            d.extend([0x01, 0x00, 0x00]);
            b.send(can_frame(true, d));
            b.seconds(0.005)?;
        }
        b.say(name, "after 20 such stops in 100 ms", "")?;
        b.send(can_frame(true, STOP[..3].to_vec()));
        b.seconds(0.05)?;
        b.say(name, "after one plain stop", "")
    }

    /// Permission of 20 ms, renewed each millisecond, across a save of the settings.
    fn save_lease(elf: &str, board: Board, pwm: u32, lease_ms: i32) -> Res<()> {
        let (mut b, mut h) = Self::held(elf, board, pwm, 0.1, true)?;
        b.conf("servo.default_timeout_s", "1")?;  // so that only the permission can run out
        // Let the longer one arrive first.
        b.robot(&mut h, 0.05, lease_ms)?;
        h.unheard = 0;
        let start = b.place();
        b.m.send_line("conf write")?;
        b.robot(&mut h, 0.15, lease_ms)?;
        let stall = h.unheard as f64 / HZ * 1e3;
        let moved = b.place() - start;
        b.say(&format!("save with a permission of {lease_ms} ms"), "after", &format!(",\"moved_rev\":{},\"longest_unread_frame_ms\":{}", js(moved), js(stall)))
    }

    fn groups(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let mut b = Self::new(elf, board, pwm)?;
        let list = b.m.command("conf list")?;
        let size = b.m.command("conf size")?;
        let names: Vec<_> = list.split_whitespace().filter(|x| *x != "OK").map(|x| format!("\"{x}\"")).collect();
        println!("{{\"case\":\"settings groups\",\"count\":{},\"names\":[{}],\"conf_size\":\"{}\"}}", names.len(), names.join(","), size.trim().replace("\r\n", " "));
        Ok(())
    }

    /// Save settings with one program, start another on the same flash.
    fn upgrade(old: &str, new: &str, board: Board, sets: &[(&str, &str)]) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        let mut m = Machine::new(&std::fs::read(old).map_err(|e| e.to_string())?, board)?;
        m.run_isrs(200, 50_000_000)?;
        for (k, v) in sets { m.command(&format!("conf set {k} {v}"))?; }
        // The save stops the main loop for tens of milliseconds, so wait instead of asking.
        m.send_line("conf write")?;
        let until = m.cpu.cycle_count + (0.25 * HZ) as u64;
        while m.cpu.cycle_count < until { m.step()?; }
        let saved: Vec<u32> = (0..1024).map(|i| m.cpu.read32(0x0807_f000 + 4 * i).unwrap()).collect();
        let used = saved.iter().rposition(|w| *w != u32::MAX).map_or(0, |i| 4 * (i + 1));
        let mut n = Machine::with_settings(&std::fs::read(new).map_err(|e| e.to_string())?, board, &saved)?;
        n.run_isrs(200, 50_000_000)?;
        let mut out = Vec::new();
        for (k, v) in sets {
            let got = n.command(&format!("conf get {k}"))?;
            out.push(format!("{{\"key\":\"{k}\",\"saved\":\"{v}\",\"after\":\"{}\"}}", got.trim()));
        }
        println!("{{\"case\":\"settings after new firmware\",\"flash_bytes\":{used},\"settings\":[{}]}}", out.join(","));
        Ok(())
    }
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.len() < 4 { return Err("usage: review ELF BOARD PWM_HZ CASE [ARGS]".into()); }
    let (elf, board) = (a[0].as_str(), Board::from_name(&a[1]).ok_or("unknown board")?);
    let pwm: u32 = a[2].parse().map_err(|e| format!("{e}"))?;
    match a[3].as_str() {
        "stop" => Bench::stop_wire(elf, board, pwm, ""),
        "stopset" => Bench::stop_wire(elf, board, pwm, "aux1.pins.0.mode"),
        "lease" => Bench::lease(elf, board, pwm),
        "trip" => Bench::trip(elf, board, pwm),
        "timed" => Bench::timed_stop(elf, board, pwm),
        "save" => Bench::save_lease(elf, board, pwm, a[4].parse().unwrap()),
        // Measurements of ../faultwire, to see that the fixes broke nothing: timing, stops COUNT, nuisance PROGRESS_ADDRESS FIRST
        "timing" => Bench::new(elf, board, pwm)?.timing(),
        "stops" => Bench::stops(elf, board, pwm, a[4].parse().unwrap()),
        "nuisance" => Bench::nuisance(elf, board, pwm, u32::from_str_radix(&a[4], 16).unwrap(), Some(a[5].parse().unwrap())),
        "groups" => Bench::groups(elf, board, pwm),
        "upgrade" => {
            let sets: Vec<(&str, &str)> = a[5..].iter().filter_map(|x| x.split_once('=')).collect();
            Bench::upgrade(elf, &a[4], board, &sets)
        }
        other => Err(format!("unknown case {other}")),
    }
}
