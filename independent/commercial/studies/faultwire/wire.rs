// ---------------------------------------------------------------------------
// The health wire and the stop input. SPDX-License-Identifier: Apache-2.0
//
//   wire ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]
//
// Measurements of ../watchdog (stuck, nuisance, save, listing, restart, timing), each also reporting the wire, and three of our own.

const PORT_A: u32 = 0x4800_0000;
const PORT_B: u32 = 0x4800_0400;
/// aux1 E carries the health signal, aux1 D the stop: PB3 and PA15 on n1, c1 and x1 (fw/moteus_controller.cc:418-421).
const HEALTH: (u32, u32) = (PORT_B, 3);
const STOP_PIN: (u32, u32) = (PORT_A, 15);
/// No receiver we propose waits longer than this for the next change, and no healthy control period is longer.
const QUIET_US: f64 = 150.0;

/// The wires fitted and the settings made, as an owner would. WIRES=0 leaves both out.
fn fit_wires(b: &mut Bench) -> Res<()> {
    if std::env::var("WIRES").as_deref() == Ok("0") { return Ok(()); }
    {
        let wd = &mut b.m.soc.borrow_mut().wd;
        wd.watch_pin = Some(HEALTH);
        wd.held = vec![(STOP_PIN, false)];
    }
    for (k, v) in [("aux1.uart.mode", "0"), ("aux1.pins.3.mode", "0"), ("aux1.pins.4.mode", "0"), ("ext_wire.stop_pin", "13"), ("ext_wire.health_pin", "14")] {
        b.conf(k, v)?;
    }
    b.isrs(100)
}

impl Bench {
    fn hold_stop(&mut self, high: bool) { self.m.soc.borrow_mut().wd.held = vec![(STOP_PIN, high)]; }

    /// What a receiver saw: the last change before the signal went quiet, and any change after that.
    fn wire(&self, at: u64) -> String {
        let soc = self.m.soc.borrow();
        let us = |c: u64| (c as f64 - at as f64) / HZ * 1e6;
        let log = &soc.wd.pin_log;
        let first = log.iter().rposition(|e| e.0 <= at);
        let Some(mut i) = first else { return format!("{{\"last_change_us\":null,\"later\":[{}]}}", log.iter().take(4).map(|e| js(us(e.0))).collect::<Vec<_>>().join(",")) };
        let before = log[..=i].windows(2).filter(|w| us(w[0].0) > -10_000.0).map(|w| us(w[1].0) - us(w[0].0)).fold(0.0, f64::max);
        while i + 1 < log.len() && us(log[i + 1].0) - us(log[i].0) <= QUIET_US { i += 1; }
        let quiet = us(self.m.cpu.cycle_count.max(soc.cycles)) - us(log[i].0) > QUIET_US;
        format!(
            "{{\"went_quiet\":{quiet},\"last_change_us\":{},\"changes_after_fault\":{},\"later\":[{}],\"longest_gap_before_us\":{}}}",
            js(us(log[i].0)), log[..=i].iter().filter(|e| e.0 > at).count(), log[i + 1..].iter().take(4).map(|e| js(us(e.0))).collect::<Vec<_>>().join(","), js(before)
        )
    }

    /// The longest wait for the next change since the log was cleared, up to now, in us. Null: it never changed.
    fn wire_gap(&self) -> String {
        let soc = self.m.soc.borrow();
        let log = &soc.wd.pin_log;
        let Some(last) = log.last() else { return "null".into() };
        let most = log.windows(2).map(|w| w[1].0 - w[0].0).max().unwrap_or(0).max(self.m.cpu.cycle_count - last.0);
        js(most as f64 / HZ * 1e6)
    }

    /// Status, once the replies to earlier frames have left.
    fn calm_status(&mut self) -> Res<(u32, u32)> { self.seconds(0.003)?; self.status() }

    /// Faults which the drive notices by itself, or should.
    fn noticed(elf: &str, board: Board, pwm: u32, name: &str, seed: u64) -> Res<()> {
        let limits = name.ends_with("limits set");
        let (mut b, mut r) = Self::commanded(elf, board, pwm, 2.0, 0.0, seed)?;
        if limits {
            b.conf("servo.fault_position_error", "0.05")?;
            b.conf("servo.fault_velocity_error", "20")?;
        }
        b.host(0.1 + 0.002 * r.next(), 2.0)?;
        let at = b.m.cpu.cycle_count;
        let half = 0.5 / f64::from(Motor::params().pole_pairs);
        let mut host = true;
        {
            let mut soc = b.m.soc.borrow_mut();
            match name.trim_end_matches(", limits set") {
                "none" => {}
                "driver chip reports a fault" => soc.inject.gate_nfault_low = true,
                "supply too high" => soc.set_bus_voltage(60.0),
                "supply too low" => soc.set_bus_voltage(3.5),
                "angle sensor slips" => soc.inject.encoder = EncoderFault::Offset(half),
                "angle sensor freezes" => {
                    let word = (soc.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
                    soc.inject.encoder = EncoderFault::Frozen(word);
                }
                "stop wire opens" => soc.wd.held = vec![(STOP_PIN, true)],
                "host sends stop" | "commands stop coming" => host = false,
                other => return Err(format!("unknown case {other}")),
            }
        }
        if name == "host sends stop" { b.send(can_frame(true, STOP[..3].to_vec())); }
        if host { b.host(0.3, 2.0)?; } else { b.seconds(0.3)?; }
        let off = b.m.soc.borrow().wd.gate_log.iter().find(|g| g.0 >= at && !g.1).map(|g| (g.0 - at) as f64 / HZ * 1e6);
        let wire = b.wire(at);
        let (mode, fault) = b.calm_status()?;
        println!("{{\"kind\":\"noticed\",\"board\":\"{}\",\"case\":\"{name}\",\"seed\":{seed},\"wire\":{wire},\"off_us\":{},\"mode\":{mode},\"fault\":{fault},\"resets\":{}}}",
            board.name(), off.map_or("null".into(), js), b.m.resets.len());
        Ok(())
    }

    /// The stop wire opened at random moments while the motor turns: when all six transistors are off, and that the drive stays off.
    fn stops(elf: &str, board: Board, pwm: u32, times: usize) -> Res<()> {
        let (mut b, mut r) = Self::commanded(elf, board, pwm, 2.0, 0.0, 77)?;
        let period = f64::from(b.period_cycles()) / HZ;
        let (mut off, mut quiet, mut held_off, mut again) = (Vec::new(), Vec::new(), 0, 0);
        for _ in 0..times {
            b.host(0.01 + 0.002 * r.next(), 2.0)?;
            // One control step of a wrong reading must not stop the motor.
            b.hold_stop(true);
            b.seconds(0.9 * period)?;
            b.hold_stop(false);
            b.host(0.003 + 0.002 * r.next(), 2.0)?;
            let s = b.calm_status()?;
            if s != (10, 0) { return Err(format!("a short disturbance stopped the motor: {s:?}")); }
            b.seconds(period * r.next())?;
            let at = b.m.cpu.cycle_count;
            b.hold_stop(true);
            b.host(0.02, 2.0)?;
            let g = b.m.soc.borrow().wd.gate_log.iter().find(|g| g.0 >= at && !g.1).map(|g| g.0).ok_or("the outputs stayed on")?;
            off.push((g - at) as f64 / HZ * 1e6);
            quiet.push((b.m.soc.borrow().wd.pin_log.last().unwrap().0 as f64 - at as f64) / HZ * 1e6);
            // The wire closes again, the host still commands: it must stay off.
            b.hold_stop(false);
            b.host(0.02, 2.0)?;
            let on = b.m.soc.borrow().wd.gate_log.iter().any(|x| x.0 > g && x.1);
            if !on && b.calm_status()? == (1, 66) { held_off += 1; }
            b.send(can_frame(true, STOP[..3].to_vec()));
            b.seconds(0.005)?;
            b.host(0.06, 2.0)?;
            if b.calm_status()? == (10, 0) { again += 1; }
        }
        println!("{{\"kind\":\"stops\",\"board\":\"{}\",\"times\":{times},\"period_us\":{},\"off_us\":[{}],\"last_change_us\":[{}],\"stayed_off\":{held_off},\"ran_again_after_a_stop\":{again}}}",
            board.name(), js(period * 1e6), off.iter().map(|x| js(*x)).collect::<Vec<_>>().join(","), quiet.iter().map(|x| js(*x)).collect::<Vec<_>>().join(","));
        Ok(())
    }

    /// Settings which cannot work, and a drive which has lost them: may the motor run, does the wire say so?
    fn setup(elf: &str, board: Board, pwm: u32) -> Res<()> {
        for (name, confs, high) in [
            ("as intended", vec![], false),
            ("stop wire open from the start", vec![], true),
            ("stop pin in use for something else", vec![("aux1.pins.3.mode", "14")], false),
            ("health pin in use for something else", vec![("aux1.pins.4.mode", "14")], false),
            ("a pin that does not exist", vec![("ext_wire.stop_pin", "19")], false),
            ("settings lost", vec![("ext_wire.stop_pin", "0"), ("ext_wire.health_pin", "0")], true),
            ("the other two pins", vec![("aux2.uart.mode", "0"), ("aux2.pins.0.mode", "0"), ("aux2.pins.3.mode", "0"), ("ext_wire.stop_pin", "20"), ("ext_wire.health_pin", "23")], false),
        ] {
            let mut b = Self::new(elf, board, pwm)?;
            b.m.use_handlers();
            b.hold_stop(high);
            if name == "the other two pins" {
                let wd = &mut b.m.soc.borrow_mut().wd;
                wd.watch_pin = Some((PORT_B, 7));
                wd.held = vec![((0x4800_1400, 1), false)];
            }
            for (k, v) in &confs { b.conf(k, v)?; }
            b.isrs(100)?;
            b.host(0.06, 0.0)?;
            b.m.soc.borrow_mut().wd.pin_log.clear();
            b.host(0.02, 0.0)?;
            let changes = b.m.soc.borrow().wd.pin_log.len();
            let (mode, fault) = b.calm_status()?;
            println!("{{\"kind\":\"setup\",\"board\":\"{}\",\"case\":\"{name}\",\"changes_in_20_ms\":{changes},\"mode\":{mode},\"fault\":{fault},\"period_us\":{}}}", board.name(), js(f64::from(b.period_cycles()) / 170.0));
        }
        Ok(())
    }
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.len() < 5 { return Err("usage: wire ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]".into()); }
    let (elf, board) = (a[0].as_str(), Board::from_name(&a[1]).ok_or("unknown board")?);
    let pwm: u32 = a[2].parse().map_err(|e| format!("{e}"))?;
    let progress = u32::from_str_radix(&a[3], 16).map_err(|e| format!("{e}"))?;
    let num = |i: usize| a.get(i).and_then(|x| x.parse::<f64>().ok()).ok_or("a number is missing".to_string());
    let text = |i: usize| a.get(i).map(|s| s.as_str()).ok_or("an argument is missing".to_string());
    match a[4].as_str() {
        "timing" => Bench::new(elf, board, pwm)?.timing(),
        "stuck" => {
            for seed in num(9)? as u64..(num(9)? + num(10)?) as u64 { Bench::stuck(elf, board, pwm, text(5)?, num(6)? as f32, num(7)? as f32, seed, num(8)?)?; }
            Ok(())
        }
        "nuisance" => Bench::nuisance(elf, board, pwm, progress, Some(num(5)? as usize)),
        "save" => Bench::save(elf, board, pwm, progress, num(5)? != 0.0, num(6)?, "", false),
        "listing" => Bench::new(elf, board, pwm)?.listing(progress, num(5)?, text(6)?, a.len() > 7),
        "restart" => Bench::restart(elf, board, pwm),
        // noticed CASE FIRST_SEED COUNT
        "noticed" => {
            for seed in num(6)? as u64..(num(6)? + num(7)?) as u64 { Bench::noticed(elf, board, pwm, text(5)?, seed)?; }
            Ok(())
        }
        "stops" => Bench::stops(elf, board, pwm, num(5)? as usize),
        "setup" => Bench::setup(elf, board, pwm),
        other => Err(format!("unknown measurement {other}")),
    }
}
