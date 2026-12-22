// ---------------------------------------------------------------------------
// The merged image. SPDX-License-Identifier: Apache-2.0
//
//   ON=torque,reflex,... image ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]
//
// ON switches additions on before every measurement: the names of features_conf, and "limits" for the encoder
// check with limits that act. PROGRESS_ADDRESS is that of moteus::g_ext_watchdog in hexadecimal, or 0.

fn switch_on(b: &mut Bench) -> Res<()> {
    let on = std::env::var("ON").unwrap_or_default();
    let known: Vec<&str> = on.split(',').filter(|f| !f.is_empty() && *f != "limits" && *f != "trip").collect();
    if !known.is_empty() { features_conf(b, &known.join(","))?; }
    if on.split(',').any(|f| f == "trip") {
        // settings/*.cfg
        b.conf("drv8323_conf.vds_lvl_mv", if b.board == Board::C1 { "260" } else { "200" })?;
    }
    if on.split(',').any(|f| f == "limits") {
        for (k, v) in LIMITS { b.conf(k, v)?; }
        b.conf("ext_supervisor.stuck_A", "20")?;
    }
    Ok(())
}

fn random_step(r: &mut u64) -> u64 {
    *r = (*r * 1_103_515_245 + 12_345) % (1 << 31);
    *r >> 8
}

/// The value of register 0x1e0 in a reply to `position_frame` followed by a query for it as 32 bits.
fn count_in(data: &[u8]) -> Option<u32> {
    let at = data.windows(3).position(|w| w == [0x29, 0xe0, 0x03])? + 3;
    Some(u32::from_le_bytes(data.get(at..at + 4)?.try_into().ok()?))
}

impl Bench {
    /// As `queries` in more.rs, with a choice of what else is in the frame.
    fn asked(&mut self, count: usize, what: &str) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.field_weakening_on()?;
        self.conf("servo.default_accel_limit", "40")?;
        self.conf("servo.default_velocity_limit", "100")?;
        self.conf("servo.default_jerk_limit", "20000")?;
        self.enter_position("d pos nan 0 nan")?;
        let period = u64::from(self.period_cycles());
        let base = position_frame(10000.0, 0.0, 0.0, 0.0, 0.0);
        let mut random = 9001u64;
        let mut sent = Vec::new();
        self.m.soc.borrow_mut().can_tx_log.clear();
        self.m.soc.borrow_mut().can_tx.clear();
        self.m.isr_samples.clear();
        let (start, steps) = (self.m.cpu.cycle_count, self.m.control_steps);
        for k in 0..count as u64 {
            self.step_to(start + k * EVERY + random_step(&mut random) % 8500)?;
            let mut data = base.clone();
            if what == "lease and clock" {
                data.extend(w32(0x180, &[((k as i32 & 0x3fff) + 1) << 16 | 20]));
                data.extend(w32(0x1d0, &[(k * 1000) as i32]));
            }
            if what != "plain" { data.extend([0x19, 0xe0, 0x03]); }
            sent.push(self.m.cpu.cycle_count);
            self.send(can_frame(true, data));
        }
        self.step_to(start + (count as u64 + 5) * EVERY)?;
        let ran = (self.m.control_steps - steps) as f64 * period as f64 / (self.m.cpu.cycle_count - start) as f64;
        let longest = self.m.isr_samples.iter().map(|s| s.cycles).max().unwrap_or(0);
        let log = self.m.soc.borrow().can_tx_log.clone();
        let bytes = self.m.soc.borrow().can_tx.last().map_or(0, |f| f.data.len());
        let reply: Vec<f64> = log.iter().zip(&sent).map(|(t, s)| *t as f64 - *s as f64).collect();
        if log.len() > sent.len() || reply.iter().any(|t| *t < 0.0) { return Err("a reply without a query".into()); }
        let late = reply.iter().filter(|t| **t > EVERY as f64).count() + sent.len() - log.len();
        let s = self.servo()?;
        println!(
            "{{\"kind\":\"asked\",\"board\":\"{}\",\"what\":\"{what}\",\"period_cycles\":{period},\"queries\":{},\"replies\":{},\"late\":{late},\
             \"reply_us\":{},\"reply_bytes\":{bytes},\"rate_kept\":{},\"isr_cycles_max\":{longest},\"resets\":{},\"mode\":{},\"fault\":{}}}",
            self.board.name(), sent.len(), log.len(), stats(reply.iter().map(|t| t / 170.0).collect()), js(ran), self.m.resets.len(), num(&s, "mode"), num(&s, "fault")
        );
        Ok(())
    }

    /// The host asks for the count of control steps every millisecond. Then the control interrupt is switched off, as in wd.rs.
    fn counter(elf: &str, board: Board, pwm: u32, times: u32) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        let mut b = Self::new(elf, board, pwm)?;
        b.m.use_handlers();
        b.enter_position("d pos nan 0 nan")?;
        let mut data = position_frame(f32::NAN, 0.5, 0.0, 1.0, 1.0);
        data.extend([0x19, 0xe0, 0x03]);
        let n = b.m.soc.borrow().pwm_irq().ok_or("no PWM interrupt")? as u32;
        let mut random = 77u64;
        let (mut healthy, mut notice, mut wrong) = (vec![], vec![], 0);
        // How the host noticed: the count stood still, went back, or no reply came.
        let (mut still, mut back, mut silent) = (0, 0, 0);
        let mut last: Option<u32> = None;
        for _ in 0..times {
            let mut stopped: Option<u64> = None;
            let begin = b.m.cpu.cycle_count;
            let stop_at = begin + 20 * EVERY + random_step(&mut random) % EVERY;
            let mut steps = (0u64, 0u64); // at the first and the last healthy reply
            let mut counts = (0u32, 0u32);
            for k in 0..30u64 {
                let at = begin + k * EVERY + random_step(&mut random) % 8500;
                if stopped.is_none() && at > stop_at {
                    b.step_to(stop_at)?;
                    while b.m.cpu.psr.value & 0x1ff != 0 { b.m.step()?; }
                    b.m.cpu.write32(0xe000_e180 + 4 * (n / 32), 1 << (n % 32)).map_err(|e| e.to_string())?;
                    stopped = Some(b.m.cpu.cycle_count);
                }
                b.step_to(at)?;
                b.m.soc.borrow_mut().can_tx.clear();
                b.send(can_frame(true, data.clone()));
                while b.m.soc.borrow().can_tx.is_empty() && b.m.cpu.cycle_count < at + EVERY - 9000 { b.m.step()?; }
                let reply = b.m.soc.borrow().can_tx.first().map(|f| f.data.clone());
                let Some(count) = reply.and_then(|d| count_in(&d)) else {
                    if stopped.is_none() { wrong += 1; continue }
                    silent += 1;
                    notice.push((b.m.cpu.cycle_count - stopped.unwrap()) as f64 / 170.0);
                    break;
                };
                if stopped.is_none() {
                    if let Some(l) = last { if k > 1 { healthy.push(f64::from(count.wrapping_sub(l))); } }
                    if k == 1 { counts.0 = count; steps.0 = b.m.control_steps; }
                    counts.1 = count; steps.1 = b.m.control_steps;
                } else if last.is_some_and(|l| count <= l) {
                    if last == Some(count) { still += 1 } else { back += 1 }
                    notice.push((b.m.cpu.cycle_count - stopped.unwrap()) as f64 / 170.0);
                    break;
                }
                last = Some(count);
            }
            // The count and the emulator's own must agree but for the step in progress.
            if (i64::from(counts.1 - counts.0) - (steps.1 - steps.0) as i64).abs() > 1 { wrong += 1000; }
            b.m.cpu.write32(0xe000_e100 + 4 * (n / 32), 1 << (n % 32)).map_err(|e| e.to_string())?;
            b.seconds(0.005)?;
            if !b.m.resets.is_empty() && b.m.stuck == Stuck::No {
                // The watchdog has restarted the drive: let it start, and clear that as a host must.
                b.seconds(0.03)?;
                b.m.command("d stop")?;
                b.enter_position("d pos nan 0 nan")?;
            }
            last = None;
        }
        println!(
            "{{\"kind\":\"counter\",\"board\":\"{}\",\"period_cycles\":{},\"stops\":{times},\"steps_between_healthy_replies\":{},\"noticed_after_us\":{},\"still\":{still},\"went_back\":{back},\"silent\":{silent},\"wrong\":{wrong},\"resets\":{}}}",
            board.name(), b.period_cycles(), stats(healthy), stats(notice), b.m.resets.len()
        );
        Ok(())
    }

    /// The whole record: one frame names a sample and asks for it and the next two.
    fn read_700(&mut self) -> Res<(u32, Vec<[u32; 5]>, usize, f64)> {
        let begin = self.m.cpu.cycle_count;
        let status = self.read32(0x190, 1)?[0];
        let n = self.read32(0x193, 1)?[0] as usize;
        let mut words: Vec<u32> = Vec::new();
        let mut frames = 0;
        while words.len() < 5 * n {
            let mut d = w32(0x191, &[(words.len() / 5) as i32]);
            d.extend([0x18, 15]);
            varuint(&mut d, 0x1a0);
            self.m.soc.borrow_mut().can_tx.clear();
            self.send(can_frame(true, d));
            let limit = self.m.cpu.cycle_count + 1_700_000;
            while self.m.soc.borrow().can_tx.is_empty() {
                if self.m.cpu.cycle_count > limit { return Err("no reply while reading the record".into()); }
                self.m.step()?;
            }
            let f = self.m.soc.borrow().can_tx[0].data.clone();
            if f.len() != 64 || f[..2] != [0x28, 15] { return Err(format!("unexpected reply {f:x?}")); }
            words.extend(f[4..].chunks_exact(4).map(|c| u32::from_le_bytes(c.try_into().unwrap())));
            frames += 1;
        }
        let rows = words.chunks_exact(5).take(n).map(|w| w.try_into().unwrap()).collect();
        Ok((status, rows, frames, (self.m.cpu.cycle_count - begin) as f64 / HZ))
    }

    fn record(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.enter_position("d pos nan 3 nan")?;
        self.start_log();
        self.seconds(0.35)?;
        let before = self.read32(0x190, 1)?[0];
        let at = self.m.cpu.cycle_count;
        self.m.soc.borrow_mut().inject.gate_nfault_low = true;
        self.seconds(0.02)?;
        // Another fault, 60 ms later: only counted.
        self.m.soc.borrow_mut().inject.gate_nfault_low = false;
        self.m.command("d stop")?;
        self.isrs(100)?;
        self.enter_position("d pos nan 3 nan")?;
        self.m.soc.borrow_mut().inject.gate_nfault_low = true;
        self.seconds(0.02)?;
        self.m.soc.borrow_mut().inject.gate_nfault_low = false;
        let early = self.read32(0x190, 1)?[0];
        self.seconds(0.4)?;
        let log = self.take_log();
        let (status, rows, frames, took) = self.read_700()?;
        let missed = self.read32(0x192, 1)?[0];
        self.write32(0x190, &[(status >> 16) as i32 + 7])?;
        let refused = self.read32(0x190, 1)?[0] == status;
        self.write32(0x190, &[(status >> 16) as i32])?;
        let cleared = self.read32(0x190, 1)?[0] == 0;
        // Compare what came before the fault with the simulated motor.
        let low = |w: u32| f64::from(w as u16 as i16);
        let high = |w: u32| f64::from((w >> 16) as u16 as i16);
        let first = rows.iter().position(|r| r[4] >> 24 != 0).unwrap_or(9999);
        let trigger = log.iter().find(|p| p.cycle > at).unwrap().cycle;
        let (mut speed, mut amps, mut turns, mut offset, mut compared) = (0f64, 0f64, 0f64, None, 0);
        for (k, r) in rows.iter().enumerate().take(first) {
            let i = log.partition_point(|p| (p.cycle as f64) < trigger as f64 + (k as f64 - first as f64) * EVERY as f64);
            if i == 0 || i >= log.len() { continue; }
            compared += 1;
            speed = speed.max((high(r[3]) * 0.01 - f64::from(log[i].velocity_rev_s)).abs());
            let c = log[i].current;
            let size = f64::from(((c[0] * c[0] + c[1] * c[1] + c[2] * c[2]) * 2.0 / 3.0).sqrt());
            amps = amps.max((low(r[1]).hypot(high(r[1])) * 0.01 - size).abs());
            // Position only up to a constant, in turns.
            let d = f64::from(r[3] & 0xffff) / 65536.0 - f64::from(log[i].position_rev);
            let d = d - *offset.get_or_insert(d);
            turns = turns.max((d - d.round()).abs());
        }
        let steady = &rows[first.min(rows.len()).saturating_sub(50)..first.min(rows.len())];
        let volts = steady.iter().map(|r| high(r[2]) * 0.01).sum::<f64>() / steady.len().max(1) as f64;
        println!(
            "{{\"kind\":\"record\",\"board\":\"{}\",\"case\":\"fault\",\"status_before\":{before},\"status_during\":{early},\"cause\":{},\"sequence\":{},\"samples\":{},\"before\":{first},\
             \"consecutive\":{},\"frames\":{frames},\"read_ms\":{},\"missed\":{missed},\"wrong_clear_refused\":{refused},\"cleared\":{cleared},\"compared\":{compared},\
             \"worst_speed_error_rev_s\":{},\"worst_current_error_A\":{},\"worst_position_error_rev\":{},\"q_V_at_3_rev_s\":{},\"bus_V\":{}}}",
            self.board.name(), status & 0xffff, status >> 16, rows.len(), rows.windows(2).all(|w| (w[1][0] as u16) == (w[0][0] as u16).wrapping_add(1)),
            js(took * 1e3), js(speed), js(amps), js(turns), js(volts), js(low(rows[0][4]) * 0.01)
        );
        // Asked for by the host while the motor holds, and read while it goes on holding.
        self.m.command("d stop")?;
        self.isrs(100)?;
        self.enter_position("d pos nan 0 nan")?;
        self.set_load(0.05);
        self.seconds(0.35)?;
        self.write32(0x194, &[1])?;
        self.seconds(0.41)?;
        self.start_log();
        let (status, rows, frames, took) = self.read_700()?;
        let moved = self.take_log();
        let still = moved.iter().map(|p| (p.position_rev - moved[0].position_rev).abs()).fold(0f32, f32::max);
        let s = self.servo()?;
        println!(
            "{{\"kind\":\"record\",\"board\":\"{}\",\"case\":\"asked while holding\",\"cause\":{},\"sequence\":{},\"samples\":{},\"frames\":{frames},\"read_ms\":{},\"moved_while_reading_rev\":{},\"mode\":{},\"fault\":{}}}",
            self.board.name(), status & 0xffff, status >> 16, rows.len(), js(took * 1e3), js(f64::from(still)), num(&s, "mode"), num(&s, "fault")
        );
        Ok(())
    }

    /// The level the firmware writes to the gate driver, by default, after setting the vendor's, and after a save and a restart.
    fn trip(&mut self, vendor: &str, low: &str) -> Res<()> {
        self.m.use_handlers();
        for (case, set) in [("default", None), ("set to the vendor's level", Some(vendor)), ("set to the lower level", Some(low)), ("saved, restarted", None)] {
            self.m.command("d stop")?;
            if let Some(v) = set { self.conf("drv8323_conf.vds_lvl_mv", v)?; }
            if case.starts_with("saved") {
                self.m.send_line("conf write")?;
                self.seconds(0.25)?;
                self.m.poll_diagnostic()?;
                self.m.system_reset("software")?;
                self.seconds(0.05)?;
            }
            self.enter_position("d pos nan 0 nan")?;
            let mv = self.m.command("conf get drv8323_conf.vds_lvl_mv")?;
            let reg = self.m.soc.borrow().gate_driver_regs[5];
            println!("{{\"kind\":\"trip\",\"board\":\"{}\",\"case\":\"{case}\",\"vds_lvl_mv\":{},\"register_5\":{reg}}}", self.board.name(), mv.trim());
        }
        Ok(())
    }

    /// The same commands at the same times, for comparing two images. `shift` delays them by that many cycles, which changes
    /// where in the control step they arrive, as nobody controls on a real drive.
    fn script(&mut self, shift: u64) -> Res<()> {
        self.enter_position("d pos nan 0 nan")?;
        self.seconds(0.05)?;
        self.step_to(self.m.cpu.cycle_count + shift)?;
        let zero = self.m.soc.borrow().encoder_position();
        self.start_log();
        let mut replies = Vec::new();
        let begin = self.m.cpu.cycle_count;
        for k in 0..600u64 {
            self.step_to(begin + k * EVERY)?;
            match k { 250 => self.set_load(0.1), 350 => self.set_load(0.0), 560 => self.m.soc.borrow_mut().inject.gate_nfault_low = true, _ => {} }
            let frame = match k {
                0..=99 => position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0),
                100..=349 => position_frame(f32::NAN, 2.0, 0.0, 1.0, 1.0),
                350..=449 => { let mut d = torque_frame(0.05); d.extend([0x14, 0x04, 0x00, 0x13, 0x0d]); d }
                _ => position_frame(f32::NAN, -1.0, 0.02, 0.5, 1.5),
            };
            self.m.soc.borrow_mut().can_tx.clear();
            // Commands stop at 480 ms for 30 ms, less than the drive's own time limit.
            if !(480..510).contains(&k) { self.send(can_frame(true, frame)); }
            self.step_to(begin + k * EVERY + EVERY / 2)?;
            if let Some(f) = self.m.soc.borrow().can_tx.first() { if k % 10 == 9 { replies.push(format!("[{k},{},{},{}]", f.data[3], f.data.len(), f.data[15])); } }
        }
        let log = self.take_log();
        let mut rows = Vec::new();
        let mut i = 0;
        for k in 1..600u64 {
            while i + 1 < log.len() && log[i].cycle < begin + k * EVERY { i += 1; }
            let p = &log[i];
            rows.push(format!("[{:.6},{:.4},{:.4},{:.5}]", f64::from(p.position_rev), p.velocity_rev_s, peak(p), p.torque_nm));
        }
        let (mode, fault) = self.status()?;
        println!("{{\"kind\":\"script\",\"board\":\"{}\",\"shift\":{shift},\"start\":{},\"mode\":{mode},\"fault\":{fault},\"replies\":[{}],\"pos_vel_ipk_torque\":[{}]}}",
            self.board.name(), js(zero), replies.join(","), rows.join(","));
        Ok(())
    }

    /// Every setting and its value.
    fn settings(&mut self) -> Res<()> {
        self.m.send_line("conf enumerate")?;
        let mut text = String::new();
        for _ in 0..40 {
            self.seconds(0.01)?;
            text.push_str(&String::from_utf8_lossy(&self.m.poll_diagnostic()?));
            if text.ends_with("OK\r\n") { break; }
        }
        let rows: Vec<String> = text.lines().map(|l| format!("\"{}\"", l.trim().replace('"', "'"))).collect();
        println!("{{\"kind\":\"settings\",\"board\":\"{}\",\"lines\":[{}]}}", self.board.name(), rows.join(","));
        Ok(())
    }

    /// Commands and questions at a steady rate, in one way of driving the motor. Parts of `what`: "reply" asks for the usual
    /// values, "count" for the step count, "lease" adds a lease and the host's clock, "timed" adds a command which waits for its
    /// time and a record being made. `keep` prints every delay. Late: no reply before the next message.
    fn steady(&mut self, how: &str, every_us: f64, count: usize, seed: u64, what: &str, keep: bool) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        if how == "field weakening" { self.field_weakening_on()?; }
        if how == "field weakening" || how == "trajectory" {
            self.conf("servo.default_accel_limit", "40")?;
            self.conf("servo.default_velocity_limit", "100")?;
        }
        if how == "field weakening" { self.conf("servo.default_jerk_limit", "20000")?; }
        self.enter_position("d pos nan 0 nan")?;
        self.send(can_frame(false, torque_frame(0.0)));
        self.seconds(0.002)?;
        let has = |p: &str| what.split('+').any(|w| w == p);
        let every = (every_us * 170.0) as u64;
        let mut random = 9001 + seed;
        let (mut sent, mut taken) = (Vec::new(), Vec::new());
        {
            let mut soc = self.m.soc.borrow_mut();
            soc.can_tx_log.clear();
            soc.can_tx.clear();
        }
        self.m.isr_samples.clear();
        let start = self.m.cpu.cycle_count;
        let mut most = 0;
        for k in 0..=count as u64 + 5 {
            // Moments are spread over 50 us, one control step at the slowest.
            let until = start + k * every + random_step(&mut random) % 8500.min(every / 4);
            let mut waiting = self.m.soc.borrow().can_rx.len();
            while self.m.cpu.cycle_count < until {
                self.m.step()?;
                let now = self.m.soc.borrow().can_rx.len();
                for _ in now..waiting { taken.push(self.m.cpu.cycle_count); }
                waiting = now;
            }
            if k >= count as u64 { continue; }
            let mut d = match how {
                "hold" => position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0),
                "torque" => torque_frame(if k % 2 == 0 { 0.02 } else { -0.02 }),
                _ => position_frame(10000.0, 0.0, 0.0, 0.0, 0.0),
            };
            d.truncate(26);
            if has("lease") {
                d.extend(w32(0x180, &[((k as i32 & 0x3fff) + 1) << 16 | 20]));
                d.extend(w32(0x1d0, &[(k as f64 * every_us) as i32]));
            }
            if has("timed") {
                // Due 0.6 of the way to the next message, by the clock just sent.
                d.extend(w32(0x1d1, &[((k as f64 + 0.6) * every_us) as i32]));
                if k == 20 { self.send(can_frame(false, w32(0x194, &[1]))); sent.push(0); }
            }
            if has("reply") { d.extend([0x14, 0x04, 0x00, 0x13, 0x0d]); }
            if has("count") { d.extend([0x19, 0xe0, 0x03]); }
            sent.push(self.m.cpu.cycle_count);
            self.send(can_frame(has("reply") || has("count"), d));
            most = most.max(self.m.soc.borrow().can_rx.len());
        }
        let longest = self.m.isr_samples.iter().map(|s| s.cycles).max().unwrap_or(0);
        let never = self.m.soc.borrow().can_rx.len();
        let us = |a: &[u64], b: &[u64]| -> Vec<f64> { a.iter().zip(b).filter(|(_, s)| **s > 0).map(|(t, s)| (*t as f64 - *s as f64) / 170.0).collect() };
        let took = us(&taken, &sent);
        sent.retain(|s| *s > 0);
        let log = self.m.soc.borrow().can_tx_log.clone();
        let reply = us(&log, &sent);
        let answers = has("reply") || has("count");
        let late = if answers { reply.iter().filter(|t| **t > every_us).count() + sent.len() - log.len() } else { took.iter().filter(|t| **t > every_us).count() + never };
        // A drive which still has a queue may not get round to this.
        self.m.soc.borrow_mut().can_rx.clear();
        self.seconds(0.02)?;
        let (mode, fault) = self.servo().map_or((-1.0, -1.0), |s| (num(&s, "mode"), num(&s, "fault")));
        let list = |v: &[f64]| v.iter().map(|t| format!("{t:.0}")).collect::<Vec<_>>().join(",");
        println!(
            "{{\"kind\":\"steady\",\"board\":\"{}\",\"how\":\"{how}\",\"what\":\"{what}\",\"every_us\":{every_us},\"seed\":{seed},\"period_cycles\":{},\"sent\":{},\"replies\":{},\"late\":{late},\
             \"never_taken\":{never},\"most_waiting\":{most},\"reply_us\":{},\"taken_us\":{},\"isr_cycles_max\":{longest},\"mode\":{mode},\"fault\":{fault}{}}}",
            self.board.name(), self.period_cycles(), sent.len(), log.len(), if reply.is_empty() { "null".into() } else { stats(reply.clone()) }, stats(took.clone()),
            if keep { format!(",\"delays_us\":[{}]", list(if answers { &reply } else { &took })) } else { String::new() }
        );
        Ok(())
    }

    /// Lists read to their very end while the motor holds. `lines` are separated by ';'. "@conf" and "@tel" stand for the
    /// layout and the values of every settings group and every telemetry group. A command goes out every `command_us`, 0 for none.
    /// `hard`: not holding but in the most demanding mode, as in `asked`.
    fn listing(&mut self, progress: u32, command_us: f64, lines: &str, hard: bool) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        let mut todo: Vec<String> = Vec::new();
        for l in lines.split(';') {
            let Some(kind) = l.strip_prefix('@') else { todo.push(l.into()); continue };
            let names = self.m.command(&format!("{kind} list"))?;
            for n in names.lines().map(str::trim).filter(|n| !n.is_empty() && *n != "OK") {
                todo.push(format!("{kind} schema {n}"));
                todo.push(format!("{kind} {} {n}", if kind == "conf" { "data" } else { "get" }));
            }
        }
        self.conf("servo.default_timeout_s", "nan")?;
        if hard {
            self.field_weakening_on()?;
            self.conf("servo.default_accel_limit", "40")?;
            self.conf("servo.default_velocity_limit", "100")?;
            self.conf("servo.default_jerk_limit", "20000")?;
        }
        self.enter_position("d pos nan 0 nan")?;
        let frame = if hard { position_frame(10000.0, 0.0, 0.0, 0.0, 0.0) } else { position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0) };
        let every = (command_us * 170.0) as u64;
        let begin = self.m.cpu.cycle_count;
        let (mut next, mut bytes, mut unfinished) = (begin, 0, 0);
        let (mut seen, mut since) = (0, begin);
        let (mut worst, mut at_line, mut first_stop) = (0u64, String::new(), None);
        let poll = can_frame(true, vec![0x42, 1, 48]);
        self.m.soc.borrow_mut().can_tx.clear();
        for l in &todo {
            self.m.send_line(l)?;
            let mut tail: Vec<u8> = Vec::new();
            let mut empty = 0;
            let whole = l.ends_with("enumerate") || l.ends_with("list");
            let limit = self.m.cpu.cycle_count + 3 * HZ as u64;
            loop {
                self.send(poll.clone());
                loop {
                    if every > 0 && self.m.cpu.cycle_count >= next {
                        next += every;
                        self.send(can_frame(false, frame.clone()));
                    }
                    self.m.step()?;
                    if progress > 0 {
                        let count = self.m.cpu.read32(progress).map_err(|e| e.to_string())?;
                        if count != seen { seen = count; since = self.m.cpu.cycle_count; }
                        let gap = self.m.cpu.cycle_count - since;
                        if gap > worst { worst = gap; at_line = l.clone(); }
                    }
                    if !self.m.soc.borrow().can_tx.is_empty() { break; }
                    if self.m.cpu.cycle_count > limit { break; }
                }
                let got: Vec<u8> = std::mem::take(&mut self.m.soc.borrow_mut().can_tx).iter()
                    .filter(|f| f.data.len() >= 3 && f.data[0] == 0x41 && f.data[1] == 1)
                    .flat_map(|f| f.data[3..(3 + f.data[2] as usize).min(f.data.len())].to_vec()).collect();
                bytes += got.len();
                empty = if got.is_empty() { empty + 1 } else { 0 };
                tail.extend(got);
                if tail.len() > 64 { tail.drain(..tail.len() - 64); }
                if whole && tail.ends_with(b"OK\r\n") || !whole && empty > 20 { break; }
                if self.m.cpu.cycle_count > limit { unfinished += 1; break; }
            }
            if first_stop.is_none() && self.m.soc.borrow().wd.gate_log.iter().any(|g| !g.1) { first_stop = Some(l.clone()); }
        }
        let took = (self.m.cpu.cycle_count - begin) as f64 / HZ;
        self.seconds(0.003)?;
        let (mode, fault) = self.status()?;
        println!(
            "{{\"kind\":\"listing\",\"board\":\"{}\",\"lines\":\"{lines}\",\"asked\":{},\"command_us\":{command_us},\"hard\":{hard},\"period_cycles\":{},\"bytes\":{bytes},\"seconds\":{},\"unfinished\":{unfinished},\
             \"longest_main_gap_ms\":{},\"during\":\"{at_line}\",\"mode\":{mode},\"fault\":{fault},\"resets\":{},\"outputs_low_during\":{}}}",
            self.board.name(), todo.len(), self.period_cycles(), js(took), if progress > 0 { js(worst as f64 / HZ * 1e3) } else { "null".into() }, self.m.resets.len(),
            first_stop.map_or("null".into(), |l| format!("\"{l}\""))
        );
        Ok(())
    }

    /// Settings saved by one image, then the other image is put into the same drive.
    fn update_from(elf: &str, other: &str, board: Board, pwm: u32) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        let mut old = Self::new(other, board, pwm)?;
        old.conf("servo.pid_position.kp", "7.25")?;
        old.conf("servo.default_timeout_s", "0.75")?;
        old.conf("drv8323_conf.tdrive_ns", "2000")?;
        let was = old.m.command("conf get drv8323_conf.vds_lvl_mv")?;
        old.m.soc.borrow_mut().wd.no_flash_stalls = true;
        old.m.send_line("conf write")?;
        old.seconds(0.25)?;
        old.m.poll_diagnostic()?;
        let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
        let mut m = Machine::new(&image, board)?;
        let mut words = 0;
        for a in (0x0807_f000u32..0x0808_0000).step_by(4) {
            let w = old.m.cpu.read32(a).map_err(|e| e.to_string())?;
            if w != u32::MAX { words += 1; }
            m.cpu.write32(a, w).map_err(|e| e.to_string())?;
        }
        m.use_handlers();
        m.run_isrs(300, CPU_LIMIT)?;
        let mut get = |k: &str| m.command(&format!("conf get {k}")).map(|v| v.trim().to_string()).unwrap_or_else(|e| e.replace('"', "'"));
        println!(
            "{{\"kind\":\"update_from\",\"board\":\"{}\",\"words_saved\":{words},\"kp\":\"{}\",\"timeout\":\"{}\",\"poles\":\"{}\",\"vds_lvl_mv_saved\":\"{}\",\"vds_lvl_mv\":\"{}\",\"tdrive_ns_saved\":2000,\"tdrive_ns\":\"{}\",\"ext_reflex_force_pin\":\"{}\"}}",
            board.name(), get("servo.pid_position.kp"), get("servo.default_timeout_s"), get("motor.poles"), was.trim(), get("drv8323_conf.vds_lvl_mv"), get("drv8323_conf.tdrive_ns"), get("ext_reflex.force_pin")
        );
        Ok(())
    }

    /// Everything switched on is saved, and is still there after a restart.
    fn keep(&mut self) -> Res<()> {
        self.m.use_handlers();
        let keys = ["ext_reflex.force_limit_N", "ext_supervisor.stuck_A", "ext_deadtime.time_ns", "ext_torque.coulomb_Nm", "ext_torque.torque_Nm.9", "motor.poles", "drv8323_conf.vds_lvl_mv"];
        let get = |b: &mut Self| -> Res<Vec<String>> { keys.iter().map(|k| Ok(format!("\"{}\"", b.m.command(&format!("conf get {k}"))?.trim()))).collect() };
        let before = get(self)?;
        self.enter_position("d pos nan 0 nan")?;
        self.m.send_line("conf write")?;
        self.host(0.25, 0.0)?;
        let (mode, fault) = self.status()?;
        self.m.poll_diagnostic()?;
        let resets = self.m.resets.len();
        self.m.system_reset("software")?;
        self.seconds(0.05)?;
        let after = get(self)?;
        println!("{{\"kind\":\"keep\",\"board\":\"{}\",\"mode\":{mode},\"fault\":{fault},\"resets_during_save\":{resets},\"longest_flash_stall_us\":{},\"before\":[{}],\"after\":[{}]}}",
            self.board.name(), js(self.m.soc.borrow().wd.longest_flash_stall as f64 / 170.0), before.join(","), after.join(","));
        Ok(())
    }
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.len() < 5 { return Err("usage: ON=... image ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]".into()); }
    let (elf, board) = (a[0].as_str(), Board::from_name(&a[1]).ok_or("unknown board")?);
    let pwm: u32 = a[2].parse().map_err(|e| format!("{e}"))?;
    let progress = u32::from_str_radix(&a[3], 16).map_err(|e| format!("{e}"))?;
    let num = |i: usize| a.get(i).and_then(|x| x.parse::<f64>().ok()).ok_or("a number is missing".to_string());
    let text = |i: usize| a.get(i).map(|s| s.as_str()).ok_or("an argument is missing".to_string());
    let new = || Bench::new(elf, board, pwm);
    match a[4].as_str() {
        "timing" => new()?.timing(),
        "margin" => new()?.margin(),
        "ram" => new()?.ram(),
        "asked" => new()?.asked(num(5)? as usize, text(6)?),
        "counter" => Bench::counter(elf, board, pwm, num(5)? as u32),
        "record" => new()?.record(),
        "reflex" => new()?.reflex(),
        "friction" => new()?.friction(),
        "sync" => sync_pair(elf, board, pwm),
        "supervisor" => supervisor(elf, board, pwm),
        "raised" => raised(elf, board, pwm),
        "trip" => new()?.trip(text(5)?, text(6)?),
        "deadtime" => new()?.deadtime(),
        "steady" => new()?.steady(text(5)?, num(6)?, num(7)? as usize, num(8)? as u64, text(9)?, a.len() > 10),
        "listing" => new()?.listing(progress, num(5)?, text(6)?, a.len() > 7),
        "script" => new()?.script(num(5)? as u64),
        "settings" => new()?.settings(),
        "update_from" => Bench::update_from(elf, text(5)?, board, pwm),
        "keep" => new()?.keep(),
        "stuck" => {
            for seed in num(9)? as u64..(num(9)? + num(10)?) as u64 {
                Bench::stuck(elf, board, pwm, text(5)?, num(6)? as f32, num(7)? as f32, seed, num(8)?)?;
            }
            Ok(())
        }
        "nuisance" => Bench::nuisance(elf, board, pwm, progress, Some(num(5)? as usize)),
        "save" => Bench::save(elf, board, pwm, progress, num(5)? != 0.0, num(6)?, "", false),
        "restart" => Bench::restart(elf, board, pwm),
        "update" => Bench::update(elf, board, pwm),
        other => Err(format!("unknown measurement {other}")),
    }
}
