
// ---------------------------------------------------------------------------
// Stuck processors, with and without ../patch. SPDX-License-Identifier: Apache-2.0
//
//   wd ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]
//
// PROGRESS_ADDRESS is that of moteus::g_ext_watchdog in hexadecimal, 0 for stock firmware.

use moteus_emulator::machine::Stuck;

struct Random(u64);
impl Random {
    fn next(&mut self) -> f64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 11) as f64 / (1u64 << 53) as f64
    }
}

const STOP: [u8; 9] = [0x01, 0x00, 0x00, 0x14, 0x04, 0x00, 0x13, 0x0d, 0x50];

fn peak(p: &PwmPeriod) -> f64 {
    p.current.iter().fold(0f32, |a, b| a.max(b.abs())) as f64
}

impl Bench {
    fn seconds(&mut self, seconds: f64) -> Res<()> {
        self.step_to(self.m.cpu.cycle_count + (seconds * HZ) as u64)
    }

    /// A drive in position mode commanded a thousand times a second, as by a robot.
    fn commanded(elf: &str, board: Board, pwm: u32, spin: f32, load: f32, seed: u64) -> Res<(Self, Random)> {
        let mut r = Random(0x9e37_79b9_7f4a_7c15 ^ (seed + 1).wrapping_mul(0x2545_f491_4f6c_dd1d));
        let mut b = Self::new(elf, board, pwm)?;
        {
            let wd = &mut b.m.soc.borrow_mut().wd;
            for _ in 0..8 { r.next(); }
            wd.lsi_hz = 29500.0 + 4500.0 * r.next();
            wd.lsi_phase = 1024.0 * r.next();
            wd.apb_phase = (8192.0 * r.next()) as u64;
        }
        b.enter_position("d pos nan 0 nan")?;
        b.set_load(load);
        b.host(0.04, spin)?;
        let t = 0.002 * r.next();
        b.host(t, spin)?;
        Ok((b, r))
    }

    /// The host goes on commanding and asking, whatever happens.
    fn host(&mut self, seconds: f64, spin: f32) -> Res<()> {
        let end = self.m.cpu.cycle_count + (seconds * HZ) as u64;
        let frame = position_frame(f32::NAN, spin, 0.0, 1.0, 1.0);
        while self.m.cpu.cycle_count < end {
            if self.m.soc.borrow().can_rx_empty() {
                self.send(can_frame(true, frame.clone()));
            }
            self.step_to(end.min(self.m.cpu.cycle_count + 170_000))?;
        }
        Ok(())
    }

    fn stuck(elf: &str, board: Board, pwm: u32, name: &str, spin: f32, load: f32, seed: u64, seconds: f64) -> Res<()> {
        let (mut b, _) = Self::commanded(elf, board, pwm, spin, load, seed)?;
        b.m.use_handlers();
        // Errors are injected while the main loop runs, except those within an interrupt.
        while !matches!(name, "none" | "core lockup" | "clock" | "clock, unlucky moment") && b.m.cpu.psr.value & 0x1ff != 0 {
            b.m.step()?;
        }
        b.start_log();
        let at = b.m.cpu.cycle_count;
        let mut clock = None;
        match name {
            "none" => {}
            "main loop" => b.m.stuck = Stuck::Main,
            // Long enough for the guard and not for a reset.
            "main loop, interrupts off briefly" => {
                use zmu_cortex_m::core::register::BaseReg;
                let until = b.m.soc.borrow().wd.last_feed + (212e-6 * HZ) as u64;
                let pc = b.m.cpu.get_pc();
                b.m.stuck = Stuck::MainMasked;
                while b.m.cpu.cycle_count < until { b.m.step()?; }
                b.m.stuck = Stuck::No;
                b.m.cpu.unmask_interrupts();
                b.m.cpu.set_pc(pc);
            }
            "main loop, interrupts off" => b.m.stuck = Stuck::MainMasked,
            // Its enable bit is cleared; everything else goes on.
            "control interrupt disabled" => {
                use zmu_cortex_m::bus::Bus;
                let n = b.m.soc.borrow().pwm_irq().ok_or("no PWM interrupt")? as u32;
                b.m.cpu.write32(0xe000_e180 + 4 * (n / 32), 1 << (n % 32)).map_err(|e| e.to_string())?;
            }
            "control interrupt" => b.m.stuck = Stuck::Control,
            "timer interrupt" => b.m.stuck = Stuck::Timer,
            "core lockup" => b.m.stuck = Stuck::Lockup,
            "hard fault" => b.m.jump_nowhere(),
            "assertion" => {
                let to = b.m.elf.function("mbed_die").ok_or("no mbed_die")?;
                use zmu_cortex_m::core::register::BaseReg;
                b.m.cpu.set_pc(to & !1);
            }
            "wrong gain sign" => b.flip_gain()?,
            // Two outputs differ for well under a hundredth of the time when the motor has little to do.
            "clock, unlucky moment" => {
                let until = at + 17_000_000;
                while { let l = b.m.soc.borrow().levels(); l == [l[0]; 3] } {
                    if b.m.cpu.cycle_count > until { return Err("the outputs never differed".into()); }
                    b.m.step()?;
                }
                clock = Some(b.m.soc.borrow_mut().stop_clock(0.02));
            }
            "clock" => clock = Some(b.m.soc.borrow_mut().stop_clock(0.02)),
            other => return Err(format!("unknown case {other}")),
        }
        if let Some((s, amps, pin)) = clock {
            let off = b.m.soc.borrow().wd.feeds > 0;
            println!(
                "{{\"kind\":\"clock\",\"board\":\"{}\",\"case\":\"{name}\",\"seed\":{seed},\"spin\":{spin},\"load\":{load},\
                 \"off_us\":{},\"cause\":{},\"peak_A\":{},\"levels\":[{},{},{}],\"lsi_hz\":{}}}",
                board.name(), if off { js(s * 1e6) } else { "null".into() }, if off { "\"IWDG\"" } else { "null" },
                js(f64::from(amps)), u8::from(pin[0]), u8::from(pin[1]), u8::from(pin[2]), js(b.m.soc.borrow().wd.lsi_hz)
            );
            return Ok(());
        }
        b.m.soc.borrow_mut().can_tx_log.clear();
        b.host(seconds, spin)?;
        let us = |c: u64| js((c - at) as f64 / HZ * 1e6);
        let gates = b.m.soc.borrow().wd.gate_log.clone();
        // When they first went off, and whether they came back.
        let off = gates.iter().find(|g| g.0 >= at && !g.1).map(|g| g.0);
        let again = off.and_then(|o| gates.iter().find(|g| g.0 > o && g.1)).map(|g| g.0);
        let last = gates.last().filter(|g| g.0 >= at && !g.1).map(|g| g.0);
        let reset = b.m.resets.first().copied();
        let reply = reset.and_then(|r| b.m.soc.borrow().can_tx_log.iter().find(|c| **c > r.0).copied());
        let answered = reset.is_some() || !b.m.soc.borrow().can_tx_log.iter().all(|c| *c < at + 17_000_000);
        let log = b.take_log();
        let start = log.first().map_or(0.0, |p| p.position_rev);
        let end = log.last().copied();
        let (mode, fault) = if matches!(name, "none" | "wrong gain sign" | "main loop, interrupts off briefly") || reset.is_some() {
            b.status()?
        } else {
            (999, 999)
        };
        let null = || "null".to_string();
        println!(
            "{{\"kind\":\"stuck\",\"board\":\"{}\",\"case\":\"{name}\",\"seed\":{seed},\"spin\":{spin},\"load\":{load},\
             \"off_us\":{},\"on_again_us\":{},\"off_for_good_us\":{},\"reset_us\":{},\"cause\":{},\"resets\":{},\"first_reply_us\":{},\"still_answers\":{answered},\
             \"mode\":{mode},\"fault\":{fault},\"peak_A\":{},\"moved_rev\":{},\"end_rev_s\":{},\"seconds\":{seconds},\"lsi_hz\":{}}}",
            board.name(), off.map_or_else(null, us), again.map_or_else(null, us), last.map_or_else(null, us), reset.map_or_else(null, |r| us(r.0)),
            reset.map_or_else(null, |r| format!("\"{}\"", r.1)), b.m.resets.len(), reply.map_or_else(null, us),
            js(log.iter().map(peak).fold(0.0, f64::max)), js(end.map_or(0.0, |p| f64::from(p.position_rev - start))),
            js(end.map_or(0.0, |p| f64::from(p.velocity_rev_s))), js(b.m.soc.borrow().wd.lsi_hz)
        );
        Ok(())
    }

    /// The position gain changes sign in memory, as a stray write could do.
    fn flip_gain(&mut self) -> Res<()> {
        use zmu_cortex_m::bus::Bus;
        const VALUE: f32 = 4.012_345;
        self.conf("servo.pid_position.kp", &VALUE.to_string())?;
        self.host(0.01, 0.0)?;
        let mut found = 0;
        for a in (0x2000_0000..0x2001_8000u32).step_by(4) {
            if self.m.cpu.read32(a) == Ok(VALUE.to_bits()) {
                self.m.cpu.write32(a, (-VALUE).to_bits()).map_err(|e| e.to_string())?;
                found += 1;
            }
        }
        if found == 0 { return Err("the gain was not found in memory".into()); }
        Ok(())
    }

    /// Watch how long the main loop goes without finishing a millisecond.
    fn gaps(&mut self, progress: u32, seconds: f64, flood: bool, frame: &[u8]) -> Res<f64> {
        use zmu_cortex_m::bus::Bus;
        let end = self.m.cpu.cycle_count + (seconds * HZ) as u64;
        let (mut seen, mut since, mut longest) = (0, self.m.cpu.cycle_count, 0);
        while self.m.cpu.cycle_count < end {
            if flood && self.m.soc.borrow().can_rx_empty() {
                self.send(can_frame(true, frame.to_vec()));
            }
            self.m.step()?;
            let count = self.m.cpu.read32(progress).map_err(|e| e.to_string())?;
            if count != seen {
                seen = count;
                since = self.m.cpu.cycle_count;
            }
            longest = longest.max(self.m.cpu.cycle_count - since);
        }
        self.m.soc.borrow_mut().can_tx.clear();
        Ok(longest as f64 / HZ * 1e3)
    }

    /// Everything that keeps the processor busy, and whether anything trips.
    fn nuisance(elf: &str, board: Board, pwm: u32, progress: u32, only: Option<usize>) -> Res<()> {
        let hold = position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0);
        type Job<'a> = (&'a str, bool, Box<dyn Fn(&mut Bench) -> Res<f64> + 'a>);
        let line = |text: &'static str, seconds: f64| {
            let hold = hold.clone();
            Box::new(move |b: &mut Bench| {
                let mut worst = 0f64;
                for l in text.split(';') {
                    b.m.send_line(l)?;
                    worst = worst.max(b.gaps(progress, seconds, false, &hold)?);
                    b.m.poll_diagnostic()?;
                }
                Ok(worst)
            }) as Box<dyn Fn(&mut Bench) -> Res<f64>>
        };
        let jobs: Vec<Job> = vec![
            ("holding, one command per ms", true, Box::new(|b| { b.host(0.2, 0.0)?; Ok(f64::NAN) })),
            ("bus never empty", true, Box::new(|b| b.gaps(progress, 0.3, true, &hold))),
            ("bus never empty, field weakening and jerk limit on", true, Box::new(|b| {
                b.field_weakening_on()?;
                b.conf("servo.default_accel_limit", "40")?;
                b.conf("servo.default_velocity_limit", "100")?;
                b.conf("servo.default_jerk_limit", "20000")?;
                b.gaps(progress, 0.3, true, &position_frame(10000.0, 0.0, 0.0, 0.0, 0.0))
            })),
            ("telemetry streaming", true, Box::new(|b| {
                b.m.stream_telemetry()?;
                let n = period_isrs(b.period_cycles(), 0.2);
                b.m.run_isrs_polling(n, 170_000)?;
                b.m.stop_telemetry()?;
                Ok(f64::NAN)
            })),
            ("save settings while holding", true, line("conf write", 0.25)),
            ("save settings while stopped", false, line("conf write", 0.25)),
            ("list all settings while holding", true, line("conf enumerate", 0.1)),
            ("reload settings while stopped", false, line("conf load", 0.1)),
            ("default settings while stopped", false, line("conf default", 0.1)),
            ("change PWM rate while holding", true, line("conf set servo.pwm_rate_hz 15000;conf set servo.pwm_rate_hz 60000;conf set servo.pwm_rate_hz 40000;conf set servo.pwm_rate_hz 30000", 0.03)),
            ("change aux port settings while stopped", false, line("conf set aux2.pins.0.mode 16;conf set aux1.spi.mode 3;conf set aux2.i2c.devices.0.type 1;conf set aux1.spi.mode 0", 0.05)),
            ("change aux port settings while holding", true, line("conf set aux2.i2c.devices.0.type 1;conf set aux2.spi.rate_hz 1000000", 0.05)),
            ("encoder calibration", false, line("d cal 0.4 s1", 1.5)),
        ];
        for (index, (name, running, job)) in jobs.into_iter().enumerate() {
            if only.is_some_and(|o| o != index) { continue; }
            let mut b = Self::new(elf, board, pwm)?;
            b.m.use_handlers();
            b.conf("servo.default_timeout_s", "nan")?;
            if running { b.enter_position("d pos nan 0 nan")?; }
            b.m.soc.borrow_mut().wd.longest_feed_gap = 0;
            let gap = job(&mut b)?;
            let (feed, resets) = (b.m.soc.borrow().wd.longest_feed_gap, b.m.resets.clone());
            // Let replies to earlier frames leave first.
            b.seconds(0.003)?;
            let trips = b.m.soc.borrow().wd.gate_log.iter().filter(|g| !g.1).count();
            let (mode, fault) = b.status()?;
            println!(
                "{{\"kind\":\"nuisance\",\"board\":\"{}\",\"pwm_arg\":{pwm},\"case\":\"{name}\",\"main_gap_ms\":{},\"feed_gap_us\":{},\
                 \"resets\":{},\"gate_low_events\":{trips},\"mode\":{mode},\"fault\":{fault}}}",
                board.name(), js(gap), js(feed as f64 / HZ * 1e6), resets.len()
            );
        }
        Ok(())
    }

    fn image(&mut self) -> Res<Vec<u32>> {
        use zmu_cortex_m::bus::Bus;
        (0x0800_0000..0x0807_f000u32).step_by(4).map(|a| self.m.cpu.read32(a).map_err(|e| e.to_string())).collect()
    }

    /// Settings saved, changed, saved again over the first ones, and read back after a restart. The first save
    /// leaves out the stops of the flash, as if the drive had been set up before this firmware was put in.
    /// The host commands a thousand times a second meanwhile if the motor holds. `extra`: settings separated by ';'.
    fn save(elf: &str, board: Board, pwm: u32, progress: u32, hold: bool, erase_ms: f64, extra: &str, cache_helps: bool) -> Res<()> {
        let mut b = Self::new(elf, board, pwm)?;
        b.m.use_handlers();
        b.m.soc.borrow_mut().wd.erase_s = erase_ms * 1e-3;
        b.m.soc.borrow_mut().wd.cache_helps = cache_helps;
        let program = b.image()?;
        for l in extra.split(';').filter(|l| !l.is_empty()) { b.m.send_line(&format!("conf set {l}"))?; b.seconds(0.03)?; b.m.poll_diagnostic()?; }
        b.conf("servo.pid_position.kp", "7.25")?;
        b.conf("servo.default_timeout_s", "0.75")?;
        b.m.soc.borrow_mut().wd.no_flash_stalls = true;
        b.m.send_line("conf write")?;
        b.seconds(0.25)?;
        b.m.poll_diagnostic()?;
        b.m.soc.borrow_mut().wd.no_flash_stalls = false;
        let first_resets = b.m.resets.len();
        b.conf("servo.pid_position.kp", "6.5")?;
        b.conf("servo.default_timeout_s", "0.65")?;
        let aux = [num(&b.m.telemetry("aux1")?, "error"), num(&b.m.telemetry("aux2")?, "error")];
        if hold { b.enter_position("d pos nan 0 nan")?; }
        {
            let wd = &mut b.m.soc.borrow_mut().wd;
            (wd.longest_feed_gap, wd.flash_stalls, wd.flash_stalled, wd.longest_flash_stall, wd.first_flash_stall, wd.cached_writes) = (0, 0, 0, 0, None, 0);
            wd.gate_log.clear();
            wd.erased.clear();
        }
        b.m.send_line("conf write")?;
        let frame = position_frame(f32::NAN, 0.0, 0.0, 1.0, 1.0);
        let gap = if progress != 0 { b.gaps(progress, 0.25, hold, &frame)? } else { b.host(if hold { 0.25 } else { 0.0 }, 0.0)?; b.seconds(if hold { 0.0 } else { 0.25 })?; f64::NAN };
        let resets: Vec<_> = b.m.resets[first_resets..].iter().map(|r| format!("\"{}\"", r.1)).collect();
        let (stalls, stalled, longest, first, feed, off, pages, cached) = {
            let s = b.m.soc.borrow();
            let w = &s.wd;
            (w.flash_stalls, w.flash_stalled, w.longest_flash_stall, w.first_flash_stall, w.longest_feed_gap, w.gate_log.iter().filter(|g| !g.1).count(), w.erased.clone(), w.cached_writes)
        };
        b.seconds(0.003)?;
        // Stock firmware may no longer answer: see ISR_HandleTimer, which can wait for the next conversion for ever.
        let answers = b.status();
        let (mode, fault) = answers.clone().unwrap_or((998, 998));
        if answers.is_ok() { b.m.poll_diagnostic()?; }
        b.m.system_reset("software")?;
        b.seconds(0.05)?;
        let kp = b.m.command("conf get servo.pid_position.kp")?;
        let timeout = b.m.command("conf get servo.default_timeout_s")?;
        let first = first.map_or("null".into(), |f| format!("[\"{}\",\"{:08x}\",{}]", b.m.elf.symbolize(f.0).replace('"', ""), f.1, f.2));
        let same = b.image()? == program;
        println!(
            "{{\"kind\":\"save\",\"board\":\"{}\",\"case\":\"{}\",\"extra\":\"{extra}\",\"aux_errors\":[{},{}],\"cache_helps\":{cache_helps},\"erase_ms\":{erase_ms},\"first_save_resets\":{first_resets},\"resets\":[{}],\"still_answers\":{},\"mode\":{mode},\"fault\":{fault},\
             \"gate_low_events\":{off},\"feed_gap_us\":{},\"main_gap_ms\":{},\"stalls\":{stalls},\"stalled_ms\":{},\"longest_stall_ms\":{},\"first_stall\":{first},\"writes_with_data_cache_on\":{cached},\
             \"pages\":{pages:?},\"program_unchanged\":{same},\"kp\":\"{}\",\"timeout\":\"{}\"}}",
            board.name(), if hold { "holding" } else { "stopped" }, aux[0], aux[1], resets.join(","), answers.is_ok(), js(feed as f64 / HZ * 1e6), js(gap), js(stalled as f64 / HZ * 1e3), js(longest as f64 / HZ * 1e3),
            kp.trim(), timeout.trim()
        );
        Ok(())
    }

    /// Settings saved, then frozen, then the host carries on.
    fn restart(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let (mut b, _) = Self::commanded(elf, board, pwm, 0.0, 0.0, 7)?;
        b.m.use_handlers();
        b.m.command("d stop")?;
        b.m.send_line("conf write")?;
        b.seconds(0.2)?;
        b.m.poll_diagnostic()?;
        b.host(0.02, 0.0)?;
        b.seconds(0.05)?;
        let before = b.status()?;
        b.m.stuck = Stuck::MainMasked;
        let at = b.m.cpu.cycle_count;
        b.m.soc.borrow_mut().can_tx_log.clear();
        b.host(1.5, 0.0)?;
        let reset = b.m.resets.first().copied();
        let reply = b.m.soc.borrow().can_tx_log.iter().find(|c| **c > reset.map_or(u64::MAX, |r| r.0)).copied();
        let after = b.status()?;
        let on = b.m.soc.borrow().wd.gate_log.iter().filter(|g| g.0 > at && g.1).count();
        b.send(can_frame(true, STOP[..3].to_vec()));
        b.seconds(0.01)?;
        let stopped = b.status()?;
        b.host(0.1, 0.0)?;
        let running = b.status()?;
        let kp = b.m.command("conf get motor.poles")?;
        println!(
            "{{\"kind\":\"restart\",\"board\":\"{}\",\"before\":[{},{}],\"reset_us\":{},\"cause\":\"{}\",\"first_reply_after_reset_us\":{},\
             \"after_1_5_s_of_commands\":[{},{}],\"gate_on_events\":{on},\"after_stop\":[{},{}],\"after_new_command\":[{},{}],\"poles\":\"{}\",\"resets\":{}}}",
            board.name(), before.0, before.1, reset.map_or(-1.0, |r| (r.0 - at) as f64 / HZ * 1e6), reset.map_or("none", |r| r.1),
            reply.zip(reset).map_or("null".into(), |(a, r)| js((a - r.0) as f64 / HZ * 1e6)),
            after.0, after.1, stopped.0, stopped.1, running.0, running.1, kp.trim(), b.m.resets.len()
        );
        Ok(())
    }

    /// Does a firmware update still get to the bootloader, and with no watchdog running?
    fn update(elf: &str, board: Board, pwm: u32) -> Res<()> {
        use zmu_cortex_m::core::register::BaseReg;
        let (mut b, _) = Self::commanded(elf, board, pwm, 0.0, 0.0, 5)?;
        b.m.use_handlers();
        let at = b.m.cpu.cycle_count;
        b.m.send_line("d flash")?;
        // The bootloader itself is not in this image; its first instruction would be here (fw/board_debug.cc).
        while b.m.cpu.get_pc() != 0x0800_c000 && b.m.cpu.cycle_count < at + 170_000_000 {
            b.m.step()?;
        }
        let there = b.m.cpu.get_pc() == 0x0800_c000;
        let took = (b.m.cpu.cycle_count - at) as f64 / HZ * 1e3;
        println!(
            "{{\"kind\":\"update\",\"board\":\"{}\",\"resets\":\"{}\",\"reached_bootloader\":{there},\"after_ms\":{},\"watchdog_running\":{},\"gates_on\":{}}}",
            board.name(), b.m.resets.iter().map(|r| r.1).collect::<Vec<_>>().join(","), js(took), b.m.soc.borrow().wd.armed(), b.m.soc.borrow().gate_on()
        );
        Ok(())
    }
}

/// ST's own examples of timeouts, from the peripheral model alone.
fn selftest() {
    use moteus_emulator::soc::Soc;
    let run = |setup: &dyn Fn(&mut Soc), step: u64, phase: (f64, u64)| -> u64 {
        let mut s = Soc::new(Board::C1);
        s.wd.lsi_hz = 32000.0;
        (s.wd.lsi_phase, s.wd.apb_phase) = phase;
        s.dma_write(0x4002_1058, 1 << 11 | 1 << 4);
        setup(&mut s);
        let begin = s.cycles;
        while s.wd.reset_request.is_none() && s.cycles < 1 << 40 {
            s.cycles += step;
            s.tick();
        }
        s.cycles - begin
    };
    let iwdg = |prescaler: u32, reload: u32, phase: f64| {
        run(&|s| {
            for (a, v) in [(0u32, 0xccccu32), (0, 0x5555), (4, prescaler), (8, reload)] { s.dma_write(0x4000_3000 + a, v); }
            s.cycles += 1_000_000;
            s.dma_write(0x4000_3000, 0xaaaa);
        }, 17 << prescaler, (phase, 0)) as f64 / HZ * 1e3
    };
    let wwdg = |divider: u32, count: u32, phase: u64| {
        run(&|s| {
            s.dma_write(0x4000_2c04, divider << 11 | 0x7f);
            s.dma_write(0x4000_2c00, 0x80 | count);
        }, 1, (0.0, phase))
    };
    let many = |f: &dyn Fn(f64) -> f64| {
        (0..64).map(|i| f(f64::from(i) / 64.0)).fold((f64::MAX, 0f64), |a, x| (a.0.min(x), a.1.max(x)))
    };
    let small = many(&|p| iwdg(0, 0, 4.0 * p));
    let ours = many(&|p| iwdg(0, 7, 4.0 * p));
    let window = many(&|p| wwdg(0, 0x45, (4096.0 * p) as u64) as f64);
    println!(
        "{{\"iwdg_div4_rl0_ms\":[{},{}],\"iwdg_div4_rl4095_ms\":{},\"iwdg_div256_rl4095_ms\":{},\"iwdg_div4_rl7_ms\":[{},{}],\
         \"wwdg_tb0_t0_pclk\":{},\"wwdg_tb0_t63_pclk\":{},\"wwdg_tb3_t63_pclk\":{},\"wwdg_tb0_t5_pclk\":[{},{}]}}",
        js(small.0), js(small.1), js(iwdg(0, 4095, 0.0)), js(iwdg(6, 4095, 0.0)), js(ours.0), js(ours.1),
        wwdg(0, 0x40, 0), wwdg(0, 0x7f, 0), wwdg(3, 0x7f, 0), window.0, window.1
    );
}

fn main() -> Res<()> {
    if std::env::args().nth(1).as_deref() == Some("selftest") {
        selftest();
        return Ok(());
    }
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.len() < 5 { return Err("usage: wd ELF BOARD PWM_HZ PROGRESS_ADDRESS MEASUREMENT [ARGS]".into()); }
    let board = Board::from_name(&a[1]).ok_or("unknown board")?;
    let pwm: u32 = a[2].parse().map_err(|e| format!("{e}"))?;
    let progress = u32::from_str_radix(&a[3], 16).map_err(|e| format!("{e}"))?;
    let num = |i: usize| a.get(i).and_then(|x| x.parse::<f64>().ok()).ok_or("a number is missing".to_string());
    match a[4].as_str() {
        "timing" => Bench::new(&a[0], board, pwm)?.timing(),
        "margin" => Bench::new(&a[0], board, pwm)?.margin(),
        // stuck CASE SPIN LOAD SECONDS FIRST_SEED COUNT
        "stuck" => {
            for seed in num(9)? as u64..(num(9)? + num(10)?) as u64 {
                Bench::stuck(&a[0], board, pwm, &a[5], num(6)? as f32, num(7)? as f32, seed, num(8)?)?;
            }
            Ok(())
        }
        // nuisance [NUMBER]
        "nuisance" => Bench::nuisance(&a[0], board, pwm, progress, a.get(5).and_then(|x| x.parse().ok())),
        // save HOLD ERASE_MS [SETTINGS [CACHE_HELPS]]
        "save" => Bench::save(&a[0], board, pwm, progress, num(5)? != 0.0, num(6)?, a.get(7).map_or("", |s| s.as_str()), a.len() > 8),
        "restart" => Bench::restart(&a[0], board, pwm),
        "update" => Bench::update(&a[0], board, pwm),
        other => Err(format!("unknown measurement {other}")),
    }
}
