
// ---------------------------------------------------------------------------
// Measurements of the additions in ../patches. SPDX-License-Identifier: Apache-2.0
//
//   ext ELF BOARD PWM_HZ MEASUREMENT [FEATURES]
//
// FEATURES is a comma separated list whose configuration is switched on.

const AUX2_ANALOG: (&str, &str) = ("aux2.pins.0.mode", "16");
/// aux2 pin 0 is PF1, ADC2 channel 10 (fw/moteus_hw.cc and moteus_controller.cc);
/// the firmware reads it from the first injected data register.
const FORCE_REGISTER: u32 = 0x5000_0180;
const FORCE_ZERO: u32 = 2048;

/// The vendor motor model's torque at a phase current (fw/test/motor_model.h).
fn model_torque(amps: f64) -> f64 {
    let kt = 1.5 * 7.0 * f64::from(8.3f32 / 304.0 / 10.5);
    let a = amps.abs();
    let t = if a < 22.5 { a * kt } else { 22.5 * kt + 0.6638 * (1.0 + (a - 22.5) * 0.02494).log2() };
    t.copysign(amps)
}

fn varuint(out: &mut Vec<u8>, mut v: u32) {
    while v >= 0x80 {
        out.push((v & 0x7f) as u8 | 0x80);
        v >>= 7;
    }
    out.push(v as u8);
}

/// Write 32 bit integers to consecutive registers.
fn w32(reg: u32, values: &[i32]) -> Vec<u8> {
    let mut d = vec![0x08, values.len() as u8];
    varuint(&mut d, reg);
    values.iter().for_each(|v| d.extend(v.to_le_bytes()));
    d
}

/// Position mode with a feedforward torque and nothing else.
fn torque_frame(nm: f32) -> Vec<u8> {
    let mut d = vec![0x01, 0x00, 10, 0x0c, 5, 0x20];
    for x in [f32::NAN, 0.0, nm, 0.0, 0.0] {
        d.extend(x.to_le_bytes());
    }
    d
}

fn features_conf(b: &mut Bench, features: &str) -> Res<()> {
    for f in features.split(',') {
        match f {
            "" => {}
            "torque" => {
                b.torque_table(80.0)?;
                b.conf("ext_torque.coulomb_Nm", "0.01")?;
                b.conf("ext_torque.load_coeff", "0.05")?;
                b.conf("ext_torque.viscous", "0.0002")?;
            }
            "analog" => b.conf(AUX2_ANALOG.0, AUX2_ANALOG.1)?,
            "reflex" => {
                b.conf(AUX2_ANALOG.0, AUX2_ANALOG.1)?;
                b.m.soc.borrow_mut().poke(FORCE_REGISTER, FORCE_ZERO);
                b.conf("ext_reflex.force_pin", "0")?;
                b.conf("ext_reflex.force_limit_N", "20")?;
                b.conf("ext_reflex.velocity_limit", "5000")?;
            }
            "supervisor" => {
                b.conf("ext_supervisor.limit_V", "1000")?;
                b.conf("ext_supervisor.sum_limit_A", "1000")?;
            }
            "deadtime" => b.conf("ext_deadtime.time_ns", "50")?,
            "recorder" | "sync" => {}
            other => return Err(format!("unknown feature {other}")),
        }
    }
    b.isrs(300)
}

impl Bench {
    fn torque_table(&mut self, max_a: f64) -> Res<()> {
        for i in 0..17 {
            let t = model_torque(max_a * f64::from(i) / 16.0);
            self.conf(&format!("ext_torque.torque_Nm.{i}"), &format!("{t:.5}"))?;
        }
        self.conf("ext_torque.max_A", &max_a.to_string())
    }

    /// 32 bit registers, read as a host would, up to 14 in a frame.
    fn read32(&mut self, reg: u32, n: usize) -> Res<Vec<u32>> {
        let mut d = vec![0x18, n as u8];
        varuint(&mut d, reg);
        {
            let mut soc = self.m.soc.borrow_mut();
            soc.can_tx.clear();
            soc.can_tx_log.clear();
        }
        self.send(can_frame(true, d));
        for _ in 0..3_000_000 {
            let reply = self.m.soc.borrow().can_tx.first().cloned();
            if let Some(f) = reply {
                if f.data[0] != 0x28 || usize::from(f.data[1]) != n {
                    return Err(format!("unexpected reply {:x?}", f.data));
                }
                let at = if reg < 0x80 { 3 } else { 4 };
                return Ok((0..n)
                    .map(|i| u32::from_le_bytes(f.data[at + 4 * i..][..4].try_into().unwrap()))
                    .collect());
            }
            self.m.step()?;
        }
        Err("no reply".into())
    }

    fn read_f32(&mut self, reg: u32) -> Res<f64> {
        Ok(f64::from(f32::from_bits(self.read32(reg, 1)?[0])))
    }

    fn write32(&mut self, reg: u32, values: &[i32]) -> Res<()> {
        self.send(can_frame(false, w32(reg, values)));
        while !self.m.soc.borrow().can_rx_empty() {
            self.m.step()?;
        }
        Ok(())
    }

    fn seconds(&mut self, s: f64) -> Res<()> {
        self.step_to(self.m.cpu.cycle_count + (s * HZ) as u64)
    }

    /// What memory is left after doing everything the timing run does.
    fn ram(&mut self) -> Res<()> {
        use zmu_cortex_m::core::register::{BaseReg, Reg};
        use zmu_cortex_m::bus::Bus;
        self.enter_position("d pos nan 2 nan")?;
        self.seconds(0.05)?;
        self.servo()?;
        let word = |m: &mut Machine, a: u32| m.cpu.read32(a).unwrap_or(0);
        // The pool on main's stack: where its data is, its size, what is used.
        let mut pool = (0, 0);
        for a in (0x2000_1000..0x2001_3ff0u32).step_by(4) {
            let (data, size) = (word(&mut self.m, a), word(&mut self.m, a + 4));
            if data == a + 12 && (size == 24000 || size == 26000) {
                pool = (size, word(&mut self.m, a + 8));
            }
        }
        // How low the stack gets, commands and control interrupts included.
        let mut lowest = u32::MAX;
        let frame = position_frame(10000.0, 0.0, 0.0, 0.0, 0.0);
        self.send(can_frame(true, frame));
        let end = self.m.cpu.cycle_count + 1_700_000;
        while self.m.cpu.cycle_count < end {
            self.m.step()?;
            let sp = self.m.cpu.get_r(Reg::SP);
            if (0x2000_0000..0x2001_4000).contains(&sp) {
                lowest = lowest.min(sp);
            }
        }
        println!(
            "{{\"kind\":\"ram\",\"board\":\"{}\",\"pool_bytes\":{},\"pool_used\":{},\
             \"lowest_stack\":{}}}",
            self.board.name(), pool.0, pool.1, lowest - 0x2000_0000
        );
        Ok(())
    }

    /// Hold a constant torque request against a stuck rotor: what is made?
    fn torque(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.conf("servo.max_current_A", "80")?;
        self.conf("servo.max_power_W", "2000")?;
        self.conf("servo.override_board_max_power", "1")?;
        self.conf("servo.enable_motor_temperature", "0")?;
        let limit: f64 = self.m.command("conf get servo.max_current_A")?.trim().parse().unwrap_or(0.0);
        self.m.soc.borrow_mut().motor().unwrap().friction_nm = 50.0;
        for method in ["linear", "vendor log model", "table"] {
            match method {
                "vendor log model" => {
                    let p = [("current_cutoff_A", 22.5), ("current_scale", 0.02494), ("torque_scale", 0.6638)];
                    for (k, v) in p {
                        self.conf(&format!("motor.rotation_{k}"), &format!("{v}"))?;
                    }
                }
                "table" => {
                    // The vendor's model is put back to linear, so it plays no part.
                    self.conf("motor.rotation_current_cutoff_A", "10000")?;
                    if self.torque_table(80.0).is_err() {
                        continue;
                    }
                }
                _ => {}
            }
            self.isrs(300)?;
            self.enter_position("d pos nan 0 nan")?;
            // Points which are not on the table's grid.
            for amps in [3.7, 12.3, 26.9, 38.1, 52.6, 66.7] {
                if amps > limit {
                    continue;
                }
                let want = model_torque(amps);
                self.send(can_frame(false, torque_frame(want as f32)));
                self.seconds(0.03)?;
                self.start_log();
                self.seconds(0.01)?;
                let log = self.take_log();
                let made = log.iter().map(|p| f64::from(p.torque_nm)).sum::<f64>() / log.len() as f64;
                let s = self.servo()?;
                println!(
                    "{{\"kind\":\"torque\",\"board\":\"{}\",\"method\":\"{method}\",\"asked_Nm\":{},\"ideal_A\":{amps},\
                     \"made_Nm\":{},\"q_A\":{},\"reported_Nm\":{},\"mode\":{},\"fault\":{},\"current_limit_A\":{limit}}}",
                    self.board.name(), js(want), js(made), js(num(&s, "q_A")), js(num(&s, "torque_Nm")),
                    num(&s, "mode"), num(&s, "fault")
                );
            }
            self.m.command("d stop")?;
            self.isrs(100)?;
        }
        Ok(())
    }

    /// Follow a slow sine through Coulomb friction, commanded at 1 kHz.
    fn friction(&mut self) -> Res<()> {
        const FRICTION: f32 = 0.03;
        self.m.soc.borrow_mut().motor().unwrap().friction_nm = FRICTION;
        self.conf("servo.pid_position.kp", "1.0")?;
        self.conf("servo.pid_position.ki", "0")?;
        self.conf("servo.pid_position.kd", "0.02")?;
        for (name, coulomb) in [
            ("none", 0.0), ("exact", FRICTION), ("20% low", 0.8 * FRICTION), ("20% high", 1.2 * FRICTION),
        ] {
            if name != "none" {
                self.conf("ext_torque.coulomb_Nm", &coulomb.to_string())?;
            }
            self.m.command("d stop")?;
            self.isrs(100)?;
            let start = self.m.command("d exact 0").map(|_| ())
                .and_then(|_| self.servo()).map(|s| num(&s, "position"))?;
            let offset = {
                let soc = self.m.soc.borrow();
                soc.encoder_position() - start
            };
            self.enter_position("d pos nan 0 nan")?;
            let mut error = Vec::new();
            for k in 0..1000 {
                let w = std::f64::consts::TAU * 2.0;
                let t = f64::from(k) * 1e-3;
                let pos = start + 0.1 * (1.0 - (w * t).cos());
                let vel = 0.1 * w * (w * t).sin();
                self.send(can_frame(true, position_frame(pos as f32, vel as f32, 0.0, 1.0, 1.0)));
                self.seconds(1e-3)?;
                if k >= 500 {
                    let next = start + 0.1 * (1.0 - (w * (t + 1e-3)).cos());
                    error.push(self.m.soc.borrow().encoder_position() - offset - next);
                }
            }
            let rms = (error.iter().map(|e| e * e).sum::<f64>() / error.len() as f64).sqrt();
            let peak = error.iter().fold(0f64, |a, e| a.max(e.abs()));
            let s = self.servo()?;
            println!(
                "{{\"kind\":\"friction\",\"board\":\"{}\",\"compensation\":\"{name}\",\"friction_Nm\":{FRICTION},\
                 \"rms_rev\":{},\"peak_rev\":{},\"mode\":{},\"fault\":{}}}",
                self.board.name(), js(rms), js(peak), num(&s, "mode"), num(&s, "fault")
            );
        }
        Ok(())
    }

    /// Time from a reading over the limit to changed duty and to no torque.
    fn reflex(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.conf("servo.pid_dq_hz", "1000")?;
        self.conf("servo.max_current_desired_rate", "0")?;
        self.conf("ext_reflex.require_lease", "1")?;
        self.conf("ext_reflex.velocity_limit", "nan")?;
        self.conf("ext_reflex.retreat_A", "5")?;
        self.conf("ext_reflex.retreat_s", "0.004")?;
        self.m.soc.borrow_mut().motor().unwrap().friction_nm = 5.0;
        self.write32(0x180, &[1 << 16 | 1000])?;
        self.enter_position("d pos nan 0 nan")?;
        let (mut write, mut effect, mut half, mut retreat) = (vec![], vec![], vec![], vec![]);
        let mut stayed = 0;
        let mut random = 777u64;
        let n = 60;
        for k in 0..n {
            let token = k + 2;
            self.m.soc.borrow_mut().poke(FORCE_REGISTER, FORCE_ZERO);
            self.write32(0x180, &[(token << 16 | 1000) as i32])?;
            self.send(can_frame(false, torque_frame(0.3)));
            self.seconds(0.006)?;
            random = (random * 1_103_515_245 + 12_345) % (1 << 31);
            self.seconds(((random >> 8) % 1000) as f64 * 1e-6)?;
            let period = u64::from(self.period_cycles());
            self.m.soc.borrow_mut().ccr_log = Some(Vec::new());
            self.start_log();
            self.step_to(self.m.cpu.cycle_count + 3 * period)?;
            let at = self.m.cpu.cycle_count;
            // 25 N against a limit of 20 N.
            self.m.soc.borrow_mut().poke(FORCE_REGISTER, FORCE_ZERO + 1024);
            self.seconds(0.0035)?;
            let ccr = self.m.soc.borrow_mut().ccr_log.take().unwrap();
            let groups: Vec<(u64, [i64; 3])> = ccr.chunks_exact(3)
                .map(|w| (w[2].0, [w[0].2 as i64, w[1].2 as i64, w[2].2 as i64])).collect();
            let threshold = (f64::from(self.arr()) * 0.02) as i64;
            if let Some(w) = groups.windows(2).find(|w| {
                w[1].0 > at && (0..3).any(|i| (w[1].1[i] - w[0].1[i]).abs() > threshold)
            }) {
                write.push((w[1].0 - at) as f64 / HZ * 1e6);
                let step = u64::from(self.arr());
                let top = self.m.soc.borrow().last_trigger();
                effect.push((w[1].0 + (top + 1000 * step - w[1].0) % step - at) as f64 / HZ * 1e6);
            }
            let log = self.take_log();
            let first = log.iter().filter(|p| p.cycle < at).last().unwrap().torque_nm;
            let time = |f: f32| log.iter()
                .find(|p| p.cycle > at && p.torque_nm * first.signum() < f * first.abs())
                .map(|p| (p.cycle - at) as f64 / HZ * 1e6);
            half.extend(time(0.5));
            retreat.extend(time(-0.2));
            // The host has not noticed and goes on commanding, with the old lease.
            self.write32(0x180, &[(token << 16 | 1000) as i32])?;
            self.send(can_frame(false, torque_frame(0.3)));
            self.start_log();
            self.seconds(0.008)?;
            let log = self.take_log();
            stayed += u32::from(log[log.len() * 3 / 4..].iter().all(|p| p.torque_nm.abs() < 0.02));
        }
        println!(
            "{{\"kind\":\"reflex\",\"board\":\"{}\",\"case\":\"force\",\"n\":{n},\"period_us\":{},\"duty_write_us\":{},\
             \"duty_effect_us\":{},\"half_torque_us\":{},\"reversed_us\":{},\"stayed_off_despite_host\":{stayed},\"trips\":{}}}",
            self.board.name(), js(f64::from(self.period_cycles()) / HZ * 1e6),
            stats(write), stats(effect), stats(half), stats(retreat), self.read32(0x182, 1)?[0]
        );
        // The lease runs out by itself although commands go on.
        self.m.soc.borrow_mut().poke(FORCE_REGISTER, FORCE_ZERO);
        self.write32(0x180, &[5000 << 16 | 20])?;
        let given = self.m.cpu.cycle_count;
        self.start_log();
        for _ in 0..50 {
            self.send(can_frame(false, torque_frame(0.3)));
            self.seconds(0.001)?;
        }
        let log = self.take_log();
        let peak = log.iter().map(|p| p.torque_nm).fold(0.0, f32::max);
        let ended = log.iter().filter(|p| p.torque_nm > 0.5 * peak).last().unwrap();
        println!(
            "{{\"kind\":\"reflex\",\"board\":\"{}\",\"case\":\"lease\",\"lease_ms\":20,\"torque_Nm\":{},\"half_torque_at_ms\":{},\"end_torque_Nm\":{}}}",
            self.board.name(), js(f64::from(peak)), js((ended.cycle - given) as f64 / HZ * 1e3),
            js(f64::from(log.last().unwrap().torque_nm))
        );
        // Speed over a limit: the joint is let go and runs away under a load.
        self.m.soc.borrow_mut().motor().unwrap().friction_nm = 0.0;
        self.conf("ext_reflex.velocity_limit", "10")?;
        self.write32(0x180, &[5001 << 16 | 5000])?;
        self.send(can_frame(false, torque_frame(0.1)));
        self.start_log();
        self.seconds(0.1)?;
        let log = self.take_log();
        let over = log.iter().find(|p| p.velocity_rev_s > 10.0).map(|p| p.cycle);
        let cut = over.and_then(|t| log.iter().find(|p| p.cycle > t && p.torque_nm < 0.0)).map(|p| p.cycle);
        println!(
            "{{\"kind\":\"reflex\",\"board\":\"{}\",\"case\":\"speed\",\"limit_rev_s\":10,\"over_to_reversed_torque_us\":{},\"cause\":{}}}",
            self.board.name(),
            js(match (over, cut) { (Some(a), Some(b)) => (b - a) as f64 / HZ * 1e6, _ => f64::NAN }),
            self.read32(0x181, 1)?[0]
        );
        Ok(())
    }

    fn read_record(&mut self) -> Res<(u32, Vec<[u32; 4]>, usize, f64)> {
        let status = self.read32(0x190, 1)?[0];
        let samples = (status >> 8 & 0xff) as usize;
        let begin = self.m.cpu.cycle_count;
        let mut words = Vec::new();
        let mut frames = 0;
        while words.len() < 4 * samples {
            // The index names a sample, so three of them (12 words) at a time.
            self.write32(0x191, &[(words.len() / 4) as i32])?;
            words.extend(self.read32(0x1a0, 12)?);
            frames += 1;
        }
        let rows = words.chunks_exact(4).take(samples).map(|w| w.try_into().unwrap()).collect();
        Ok((status, rows, frames, (self.m.cpu.cycle_count - begin) as f64 / HZ))
    }

    fn recorder(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.enter_position("d pos nan 5 nan")?;
        self.start_log();
        self.seconds(0.15)?;
        let empty = self.read32(0x190, 1)?[0];
        let at = self.m.cpu.cycle_count;
        self.m.soc.borrow_mut().inject.gate_nfault_low = true;
        self.seconds(0.05)?;
        // A second fault, before the first has been read.
        self.m.soc.borrow_mut().inject.gate_nfault_low = false;
        self.m.command("d stop")?;
        self.isrs(100)?;
        self.enter_position("d pos nan 5 nan")?;
        self.seconds(0.12)?;
        self.m.soc.borrow_mut().inject.gate_nfault_low = true;
        self.seconds(0.05)?;
        let log = self.take_log();
        let (status, rows, frames, seconds) = self.read_record()?;
        self.write32(0x190, &[(status >> 16) as i32 + 7])?;
        let refused = self.read32(0x190, 1)?[0] == status;
        self.write32(0x190, &[(status >> 16) as i32])?;
        let (second, rows2, _, _) = self.read_record()?;
        self.write32(0x190, &[(second >> 16) as i32])?;
        let cleared = self.read32(0x190, 1)?[0] == 0;
        // Compare with what the simulated motor did. The first sample with the fault
        // code is the trigger step; every other sample is 0.5 ms from the one before.
        let low = |w: u32| (w & 0xffff) as u16 as i16;
        let high = |w: u32| (w >> 16) as u16 as i16;
        let first = rows.iter().position(|r| r[3] >> 24 != 0).unwrap_or(999);
        let trigger = log.iter().find(|p| p.cycle > at).unwrap().cycle;
        let mut worst = (0f64, 0f64);
        for (k, r) in rows.iter().enumerate() {
            let t = trigger as f64 + (k as f64 - first as f64) * 85_000.0;
            let i = log.partition_point(|p| (p.cycle as f64) < t);
            if i == 0 || i >= log.len() { continue; }
            if k >= first { break; } // the bridge opens part way through a step
            worst.0 = worst.0.max((f64::from(high(r[2])) * 0.01 - f64::from(log[i].velocity_rev_s)).abs());
            let c = log[i].current;
            let size = ((c[0] * c[0] + c[1] * c[1] + c[2] * c[2]) * 2.0 / 3.0).sqrt();
            let q = (f64::from(low(r[1])).powi(2) + f64::from(high(r[1])).powi(2)).sqrt() * 0.01;
            worst.1 = worst.1.max((q - f64::from(size)).abs());
        }
        let ticks: Vec<u32> = rows.iter().map(|r| r[0] & 0xffff).collect();
        println!(
            "{{\"kind\":\"recorder\",\"board\":\"{}\",\"status_before\":{empty},\"cause\":{},\"samples\":{},\"before\":{first},\
             \"consecutive\":{},\"frames_to_read\":{frames},\"read_ms\":{},\"wrong_clear_refused\":{refused},\
             \"second_sequence\":{},\"second_samples\":{},\"second_cause\":{},\"cleared\":{cleared},\
             \"worst_velocity_error\":{},\"worst_current_error_A\":{},\"missed\":{},\
             \"sample_0\":{:?},\"sample_at_trigger\":{:?}}}",
            self.board.name(), status & 0xff, rows.len(), ticks.windows(2).all(|w| w[1] == (w[0] + 1) % 65536),
            js(seconds * 1e3), second >> 16, rows2.len(), second & 0xff,
            js(worst.0), js(worst.1), self.read32(0x192, 1)?[0], rows[0], rows.get(first).copied().unwrap_or_default()
        );
        Ok(())
    }

    /// Torque ripple at constant slow speed with switching dead time.
    fn deadtime(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.conf("servo.pid_dq_hz", "400")?;
        for (dead, comp, band) in [
            (0.0, 0.0, 0.1), (400e-9, 0.0, 0.1), (400e-9, 400.0, 0.1), (400e-9, 400.0, 0.5),
            (400e-9, 300.0, 0.1), (400e-9, 500.0, 0.1),
        ] {
            self.conf("ext_deadtime.time_ns", &comp.to_string())?;
            self.conf("ext_deadtime.band_A", &band.to_string())?;
            self.m.soc.borrow_mut().inject.dead_time_s = dead;
            self.set_load(-0.05);
            self.enter_position("d pos nan 4 nan")?;
            self.seconds(0.4)?;
            self.start_log();
            self.seconds(0.25)?;
            let log = self.take_log();
            let torque: Vec<f64> = log.iter().map(|p| f64::from(p.torque_nm)).collect();
            let mean = torque.iter().sum::<f64>() / torque.len() as f64;
            let rms = (torque.iter().map(|t| (t - mean).powi(2)).sum::<f64>() / torque.len() as f64).sqrt();
            let speed: Vec<f64> = log.iter().map(|p| f64::from(p.velocity_rev_s)).collect();
            let mean_speed = speed.iter().sum::<f64>() / speed.len() as f64;
            let ripple = (speed.iter().map(|t| (t - mean_speed).powi(2)).sum::<f64>() / speed.len() as f64).sqrt();
            println!(
                "{{\"kind\":\"deadtime\",\"board\":\"{}\",\"dead_ns\":{},\"compensated_ns\":{comp},\"band_A\":{band},\"mean_Nm\":{},\"ripple_rms_Nm\":{},\"speed\":{},\"speed_ripple_rms\":{}}}",
                self.board.name(), js(f64::from(dead) * 1e9), js(mean), js(rms), js(mean_speed), js(ripple)
            );
        }
        Ok(())
    }

    /// The host's clock runs `ppm` fast of this drive's, and the host is told when
    /// its own frame went out with an error of up to `jitter_us` either way.
    fn sync(&mut self, ppm: f64, jitter_us: f64, seed: u64) -> Res<Vec<f64>> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.conf("servo.pid_dq_hz", "400")?;
        self.m.soc.borrow_mut().motor().unwrap().friction_nm = 5.0;
        self.enter_position("d pos nan 0 nan")?;
        let origin = self.m.cpu.cycle_count as f64;
        let cycle_of = move |us: f64| (origin + us * 170.0 * (1.0 + ppm * 1e-6)) as u64;
        // The same pseudo random host for every drive; the drive's phase differs.
        let mut random = 4242u64;
        let mut uniform = || {
            random = (random * 1_103_515_245 + 12_345) % (1 << 31);
            (random >> 8) as f64 / f64::from(1 << 23)
        };
        let host_epoch = 1_000_000_000.0 + seed as f64 * 0.0;
        let mut errors = Vec::new();
        let mut on = false;
        for k in 0..180u32 {
            // Every 5 ms: the clock, with where it was a moment ago measured.
            let t = 1000.0 + f64::from(k) * 5000.0 + uniform() * 500.0;
            let said = t + (uniform() * 2.0 - 1.0) * jitter_us;
            let due = f64::from(k) * 5000.0 + 1000.0 + 3000.0 + (uniform() * 1000.0).round();
            self.step_to(cycle_of(t))?;
            self.send(can_frame(false, w32(0x1d0, &[(host_epoch + said) as i32])));
            self.step_to(cycle_of(t + 700.0))?;
            on = !on;
            let mut d = torque_frame(if on { 0.4 } else { 0.0 });
            d.extend(w32(0x1d1, &[(host_epoch + due) as i32]));
            if k < 5 { continue; }
            self.m.soc.borrow_mut().ccr_log = Some(Vec::new());
            self.send(can_frame(false, d));
            self.step_to(cycle_of(due + 400.0))?;
            let log = self.m.soc.borrow_mut().ccr_log.take().unwrap();
            let groups: Vec<(u64, [i64; 3])> = log.chunks_exact(3)
                .map(|w| (w[2].0, [w[0].2 as i64, w[1].2 as i64, w[2].2 as i64])).collect();
            let volts = 0.4 / f64::from(8.3f32 / 304.0) * 28.6e-6 * std::f64::consts::TAU * 400.0;
            let threshold = ((0.4 * volts / 24.0 * f64::from(self.arr())) as i64).max(3);
            let found = groups.windows(2).find(|w| (0..3).any(|i| (w[1].1[i] - w[0].1[i]).abs() > threshold));
            if k >= 60 {
                errors.push(found.map_or(f64::NAN, |w| w[1].0 as f64 / 170.0 - cycle_of(due) as f64 / 170.0));
            }
        }
        Ok(errors)
    }
}

fn sync_pair(elf: &str, board: Board, pwm: u32) -> Res<()> {
    // Rows: this drive's clock against the host, with the host's own jitter.
    for (name, a, b, jitter) in [
        ("equal clocks", 0.0, 0.0, 0.0),
        ("+3000 and -3000 ppm", 3000.0, -3000.0, 0.0),
        ("+100 and -100 ppm, host late by up to 100 us either way", 100.0, -100.0, 100.0),
    ] {
        let mut runs = Vec::new();
        let mut status = Vec::new();
        for (ppm, seed) in [(a, 0), (b, 1)] {
            let mut bench = Bench::new(elf, board, pwm)?;
            // A different phase of the control loop.
            bench.seconds(0.0101 + seed as f64 * 0.013_337)?;
            runs.push(bench.sync(ppm, jitter, seed)?);
            let r = bench.read32(0x1d0, 2)?;
            let u = bench.read32(0x1d4, 3)?;
            status.push(format!("[{},{},{},{},{},{}]", r[0], r[1], u[0], u[1], u[2], js(bench.read_f32(0x1d3)? * 1e6)));
        }
        let apart: Vec<f64> = runs[0].iter().zip(&runs[1]).map(|(x, y)| x - y).collect();
        let lost = apart.iter().filter(|x| x.is_nan()).count();
        let good = |v: &[f64]| stats(v.iter().cloned().filter(|x| x.is_finite()).collect());
        println!(
            "{{\"kind\":\"sync\",\"board\":\"{}\",\"case\":\"{name}\",\"jitter_us\":{jitter},\"duty_write_after_due_us_a\":{},\
             \"duty_write_after_due_us_b\":{},\"a_minus_b_us\":{},\"not_seen\":{lost},\
             \"syncs_executed_unseen_refused_late_ratePpm\":[{}]}}",
            board.name(), good(&runs[0]), good(&runs[1]), good(&apart), status.join(",")
        );
    }
    Ok(())
}

const LIMITS: &[(&str, &str)] = &[
    ("ext_supervisor.limit_V", "0.5"), ("ext_supervisor.limit_ohm", "0.03"),
    ("ext_supervisor.sum_limit_A", "3"), ("ext_supervisor.stuck_A", "3"),
];

/// Every encoder fault of the first round, with the supervisor watching.
fn supervisor(elf: &str, board: Board, pwm: u32) -> Res<()> {
    let set = |f: EncoderFault| move |m: &mut Machine| m.soc.borrow_mut().inject.encoder = f;
    let freeze = |m: &mut Machine| {
        let mut soc = m.soc.borrow_mut();
        let word = (soc.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
        soc.inject.encoder = EncoderFault::Frozen(word);
    };
    let quarter = 0.25 / 7.0;
    let noisy = |m: &mut Machine| {
        let mut soc = m.soc.borrow_mut();
        soc.inject.current_noise = 4.0;
        soc.inject.encoder_noise = 1.0 / 16384.0;
        soc.inject.encoder_eccentric = 1.0 / 360.0;
    };
    let run = |name: &str, spin: f32, load: f32, more: &[(&str, &str)], apply: &dyn Fn(&mut Machine)| {
        let confs = [LIMITS, more].concat();
        Bench::inject_case(elf, board, pwm, "supervisor", name, spin, load, &confs, 0.3, apply)
    };
    // The current loop has to be faster than the test pattern.
    let probe: &[(&str, &str)] = &[
        ("servo.pid_dq_hz", "400"), ("ext_supervisor.probe_A", "1.0"),
        ("ext_supervisor.probe_every_s", "0.1"),
    ];
    let hot = format!("{}", Motor::params().resistance_ohm * 0.7);
    run("healthy, turning", 2.0, 0.0, &[], &|_| {})?;
    run("healthy, noisy sensors, turning", 2.0, 0.0, &[], &noisy)?;
    run("healthy, noisy sensors, fast", 30.0, 0.0, &[], &noisy)?;
    run("healthy, noisy, 400 ns dead time not corrected", 2.0, 0.1, &[], &|m| {
        noisy(m);
        m.soc.borrow_mut().inject.dead_time_s = 400e-9;
    })?;
    run("healthy, load step", 2.0, 0.0, &[], &|m| m.soc.borrow_mut().motor().unwrap().load_nm = 0.2)?;
    run("healthy, noisy, resistance 43% above setting, loaded", 2.0, 0.2, &[("motor.resistance_ohm", &hot)], &noisy)?;
    run("healthy, noisy, holding, tested at rest", 0.0, 0.0, probe, &noisy)?;
    run("frozen, turning", 2.0, 0.0, &[], &freeze)?;
    run("frozen, turning at 10 rev/s", 10.0, 0.0, &[], &freeze)?;
    run("frozen, turning slowly", 0.2, 0.0, &[], &freeze)?;
    run("frozen, holding load", 0.0, 0.1, &[], &freeze)?;
    run("frozen at rest, no load", 0.0, 0.0, &[], &freeze)?;
    run("frozen at rest, no load, tested at rest", 0.0, 0.0, probe, &freeze)?;
    run("all ones, turning", 2.0, 0.0, &[], &set(EncoderFault::Stuck(0xffff)))?;
    run("all zeros, turning", 2.0, 0.0, &[], &set(EncoderFault::Stuck(0)))?;
    run("all ones at rest, tested at rest", 0.0, 0.0, probe, &set(EncoderFault::Stuck(0xffff)))?;
    run("slipped 30 deg electrical, turning at 2 rev/s", 2.0, 0.0, &[], &set(EncoderFault::Offset(quarter / 3.0)))?;
    run("slipped 30 deg electrical, turning at 12 rev/s", 12.0, 0.0, &[], &set(EncoderFault::Offset(quarter / 3.0)))?;
    run("slipped 90 deg electrical, turning at 5 rev/s", 5.0, 0.0, &[], &set(EncoderFault::Offset(quarter)))?;
    run("slipped 90 deg electrical, turning", 2.0, 0.0, &[], &set(EncoderFault::Offset(quarter)))?;
    run("slipped 180 deg electrical, turning", 2.0, 0.0, &[], &set(EncoderFault::Offset(2.0 * quarter)))?;
    run("phase A sensor stuck at zero current, loaded", 2.0, 0.2, &[],
        &|m| m.soc.borrow_mut().inject.current_counts[0] = Some(2048))?;
    run("phase A sensor 5 A off", 2.0, 0.0, &[],
        &|m| m.soc.borrow_mut().inject.current_counts[0] = Some(2300))?;
    Ok(())
}

fn main() -> Res<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() < 4 {
        return Err("usage: ext ELF BOARD PWM_HZ MEASUREMENT [FEATURES]".into());
    }
    let elf = args[0].as_str();
    let board = Board::from_name(&args[1]).ok_or("unknown board")?;
    let pwm: u32 = args[2].parse().map_err(|e| format!("{}: {e}", args[2]))?;
    let features = args.get(4).map_or("", String::as_str);
    if args[3] == "program" {
        use zmu_cortex_m::bus::Bus;
        // A bare metal program: run it, print the first words of its memory.
        let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
        let mut m = Machine::with_ram_program(&image, 0x1000_0000, board)?;
        m.run_until_spin(200_000_000)?;
        let count: u32 = features.parse().map_err(|_| "how many words?")?;
        let words: Vec<String> = (0..count)
            .map(|k| m.cpu.read32(0x2000_0000 + 4 * k).map_or("-1".into(), |w| w.to_string()))
            .collect();
        println!("[{}]", words.join(","));
        return Ok(());
    }
    match args[3].as_str() {
        "supervisor" => return supervisor(elf, board, pwm),
        "sync" => return sync_pair(elf, board, pwm),
        _ => {}
    }
    let mut b = Bench::new(elf, board, pwm)?;
    match args[3].as_str() {
        "torque" => return b.torque(),
        "deadtime" => return b.deadtime(),
        _ => features_conf(&mut b, features)?,
    }
    match args[3].as_str() {
        "ram" => b.ram(),
        "timing" => b.timing(),
        "margin" => b.margin(),
        "friction" => b.friction(),
        "reflex" => b.reflex(),
        "recorder" => b.recorder(),
        other => Err(format!("unknown measurement {other}")),
    }
}
