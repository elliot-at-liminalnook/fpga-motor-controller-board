//! Measurements on the unmodified moteus firmware, printed as JSON lines.
//!
//! SPDX-License-Identifier: Apache-2.0
//!
//!   probe ELF BOARD PWM_HZ timing|margin|latency|timeout|encoder|gate|info
//!
//! PWM_HZ of 0 keeps the board's default.  Times are core clock cycles at
//! 170 MHz unless a name says otherwise.

use moteus::reader::Value;
use moteus_emulator::motor::Motor;
use moteus_emulator::soc::{CanFrame, EncoderFault, PwmPeriod};
use moteus_emulator::{Board, Machine};

type Res<T> = Result<T, String>;
const HZ: f64 = 170e6;
const CPU_LIMIT: u64 = 50_000_000_000;

struct Bench {
    m: Machine,
    board: Board,
}

fn num(v: &Value, field: &str) -> f64 {
    v.get_path(field).and_then(Value::as_f64).unwrap_or(f64::NAN)
}

fn js(x: f64) -> String {
    if x.is_finite() { format!("{x:.6}") } else { "null".into() }
}

fn stats(mut v: Vec<f64>) -> String {
    if v.is_empty() {
        return "null".into();
    }
    v.sort_by(f64::total_cmp);
    let at = |q: f64| v[((v.len() - 1) as f64 * q).round() as usize];
    format!(
        "{{\"n\":{},\"min\":{},\"p50\":{},\"p90\":{},\"p99\":{},\"max\":{}}}",
        v.len(), js(at(0.0)), js(at(0.5)), js(at(0.9)), js(at(0.99)), js(at(1.0))
    )
}

/// A register protocol frame: position mode, then position, velocity,
/// feedforward torque, kp scale, kd scale (registers 0x020..0x024), with a
/// query of mode, position, velocity, torque and of voltage..fault.
/// Layout: docs/protocol/registers.md of the vendor tree.
fn position_frame(pos: f32, vel: f32, ff: f32, kp: f32, kd: f32) -> Vec<u8> {
    let mut d = vec![0x01, 0x00, 10, 0x0c, 5, 0x20];
    for x in [pos, vel, ff, kp, kd] {
        d.extend(x.to_le_bytes());
    }
    d.extend([0x14, 0x04, 0x00, 0x13, 0x0d]);
    d
}

fn can_frame(reply: bool, mut data: Vec<u8>) -> CanFrame {
    let size = [8, 12, 16, 20, 24, 32, 48, 64].into_iter().find(|&l| l >= data.len()).unwrap();
    data.resize(size, 0x50);
    let id = if reply { 0x8001 } else { 1 };
    CanFrame { id, extended: id > 0x7ff, data }
}

/// Where the processor spent its time.
#[derive(Default)]
struct Load {
    total: u64,
    thread: u64,
    isrs: usize,
    reply: Vec<f64>,
    unanswered: usize,
}

impl Bench {
    fn new(elf: &str, board: Board, pwm: u32) -> Res<Self> {
        let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
        let mut m = Machine::new(&image, board)?;
        m.run_isrs(100, 50_000_000)?;
        if pwm != 0 {
            m.command(&format!("conf set servo.pwm_rate_hz {pwm}"))?;
        }
        m.attach_motor()?;
        // The vendor's emulator leaves the FET thermistor at mid scale, which
        // the firmware reads as about 63 C and cuts the current limit for.
        // 862 counts is 30 C by the firmware's own table (fw/thermistor.h).
        // ADC4 measures only that on these boards; 0xff is any channel.
        assert!(board != Board::R4);
        m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862);
        let p = Motor::params();
        for (key, value) in [
            ("motor.poles", (2 * p.pole_pairs) as f32),
            ("motor.resistance_ohm", p.resistance_ohm),
            ("motor.inductance_d_H", p.inductance_h),
            ("motor.inductance_q_H", p.inductance_h),
            ("motor.Kv", p.kv),
            ("servopos.position_min", f32::NAN),
            ("servopos.position_max", f32::NAN),
        ] {
            m.command(&format!("conf set {key} {value}").replace("NaN", "nan"))?;
        }
        Ok(Self { m, board })
    }

    fn conf(&mut self, key: &str, value: &str) -> Res<()> {
        self.m.command(&format!("conf set {key} {value}")).map(|_| ())
    }

    fn servo(&mut self) -> Res<Value> {
        self.m.telemetry("servo_stats")
    }

    fn isrs(&mut self, n: usize) -> Res<()> {
        self.m.run_isrs(n, CPU_LIMIT)
    }

    fn enter_position(&mut self, command: &str) -> Res<()> {
        self.m.command(command)?;
        for _ in 0..80 {
            self.isrs(100)?;
            if num(&self.servo()?, "mode") as u32 == 10 {
                return Ok(());
            }
        }
        let s = self.servo()?;
        Err(format!("position mode not reached: mode {} fault {}", num(&s, "mode"), num(&s, "fault")))
    }

    fn arr(&self) -> u32 {
        let soc = self.m.soc.borrow();
        soc.peek(soc.pwm_timer().unwrap() + 0x2c)
    }

    /// Control interrupts per PWM period: 1 up to 30 kHz, else every second.
    fn divisor(&self) -> u32 {
        if 170_000_000 / (2 * self.arr()) > 30_050 { 2 } else { 1 }
    }

    fn period_cycles(&self) -> u32 {
        2 * self.arr() * self.divisor()
    }

    fn send(&mut self, frame: CanFrame) {
        self.m.soc.borrow_mut().can_send(frame);
    }

    fn step_to(&mut self, cycle: u64) -> Res<()> {
        while self.m.cpu.cycle_count < cycle {
            self.m.step()?;
        }
        Ok(())
    }

    /// Run while accounting for thread (background) time, optionally with one
    /// command-and-query frame every `every` cycles.
    fn run_loaded(&mut self, isrs: usize, frame: Option<(Vec<u8>, u64)>) -> Res<Load> {
        let mut load = Load::default();
        let target = self.m.isr_samples.len() + isrs;
        let steps = self.m.control_steps;
        let begin = self.m.cpu.cycle_count;
        let stop = begin + isrs as u64 * u64::from(self.period_cycles());
        let mut next = begin;
        let mut asked: Option<u64> = None;
        self.m.soc.borrow_mut().can_tx_log.clear();
        self.m.soc.borrow_mut().can_tx.clear();
        while self.m.isr_samples.len() < target && self.m.cpu.cycle_count < stop {
            let now = self.m.cpu.cycle_count;
            if let Some((data, every)) = frame.as_ref() {
                if asked.is_some() && !self.m.soc.borrow().can_tx_log.is_empty() {
                    let at = self.m.soc.borrow().can_tx_log[0];
                    load.reply.push((at - asked.unwrap()) as f64);
                    asked = None;
                    self.m.soc.borrow_mut().can_tx_log.clear();
                    self.m.soc.borrow_mut().can_tx.clear();
                }
                if now >= next {
                    next += every;
                    if asked.is_some() {
                        load.unanswered += 1;
                    } else {
                        self.send(can_frame(true, data.clone()));
                        asked = Some(now);
                    }
                }
            }
            let thread = self.m.cpu.psr.value & 0x1ff == 0;
            self.m.step()?;
            if thread && self.m.cpu.psr.value & 0x1ff == 0 {
                load.thread += self.m.cpu.cycle_count - now;
            }
        }
        load.total = self.m.cpu.cycle_count - begin;
        load.isrs = (self.m.control_steps - steps) as usize;
        Ok(load)
    }

    fn measure(&mut self, name: &str, isrs: usize, expect_mode: u32) -> Res<()> {
        self.m.isr_samples.clear();
        self.m.soc.borrow_mut().ccr_log = Some(Vec::new());
        self.m.soc.borrow_mut().pwm_log = Some(Vec::new());
        let load = self.run_loaded(isrs, None)?;
        let ccr = self.m.soc.borrow_mut().ccr_log.take().unwrap();
        let tops: Vec<u64> =
            self.m.soc.borrow_mut().pwm_log.take().unwrap().iter().map(|p| p.cycle).collect();
        // The last of the three compare writes of each interrupt, from the top
        // of the count at which that interrupt's currents were sampled.
        let period = u64::from(self.period_cycles());
        let anchor = *tops.last().unwrap_or(&0);
        let isr_cycles: Vec<f64> = self.m.isr_samples.iter().map(|s| s.cycles as f64).collect();
        let mut writes: Vec<f64> = Vec::new();
        let longest = isr_cycles.iter().cloned().fold(0.0, f64::max);
        for w in ccr.chunks(3) {
            let at = w[w.len() - 1].0;
            let mut phase = ((at + 1000 * period - anchor % period) % period) as f64;
            if phase > longest + 200.0 {
                // The anchor was the other PWM period of a divided interrupt.
                phase = (phase + period as f64 / 2.0) % period as f64;
            }
            writes.push(phase);
        }
        let timers: Vec<f64> = self.m.isr_samples.iter().map(|s| f64::from(s.final_timer)).collect();
        let instructions: Vec<f64> =
            self.m.isr_samples.iter().map(|s| s.instructions as f64).collect();
        let s = self.servo()?;
        let mode = num(&s, "mode") as u32;
        println!(
            "{{\"kind\":\"timing\",\"board\":\"{}\",\"mode_name\":\"{name}\",\"mode\":{mode},\
             \"mode_ok\":{},\"fault\":{},\"arr\":{},\"divisor\":{},\"period_cycles\":{},\
             \"isr_cycles\":{},\"final_timer\":{},\"duty_write_after_sample\":{},\
             \"instructions\":{},\"background_fraction\":{},\"background_cycles_per_period\":{},\
             \"velocity\":{},\"q_A\":{},\"d_A\":{},\"bus_V\":{},\"fet_C\":{}}}",
            self.board.name(),
            mode == expect_mode,
            num(&s, "fault"),
            self.arr(),
            self.divisor(),
            self.period_cycles(),
            stats(isr_cycles),
            stats(timers),
            stats(writes),
            stats(instructions),
            js(load.thread as f64 / load.total as f64),
            js(load.thread as f64 / load.isrs as f64),
            js(num(&s, "velocity")),
            js(num(&s, "q_A")),
            js(num(&s, "d_A")),
            js(num(&s, "bus_V")),
            js(num(&s, "filt_fet_temp_C")),
        );
        Ok(())
    }

    fn set_load(&mut self, nm: f32) {
        self.m.soc.borrow_mut().motor().unwrap().load_nm = nm;
    }

    fn field_weakening_on(&mut self) -> Res<()> {
        self.conf("servo.bemf_feedforward", "1.0")?;
        self.conf("servo.bemf_feedforward_override", "1")?;
        self.conf("servo.fw.enable", "1")
    }

    fn timing(&mut self) -> Res<()> {
        self.isrs(200)?;
        self.measure("idle", 600, 0)?;
        self.enter_position("d pos nan 0 nan")?;
        self.measure("position hold", 600, 10)?;
        self.set_load(0.1);
        self.isrs(2000)?;
        self.measure("hold against 0.1 Nm", 600, 10)?;
        self.set_load(0.0);
        self.m.command("d pos nan 2 nan")?;
        self.isrs(1500)?;
        self.measure("constant velocity", 600, 10)?;
        // The vendor's dynamometer worst case: limited trajectory.
        self.m.command("d pos 10000 nan 0 a40 v100")?;
        self.isrs(200)?;
        self.measure("trajectory", 600, 10)?;
        self.m.command("d stop")?;
        self.isrs(200)?;
        self.field_weakening_on()?;
        self.enter_position("d pos 10000 nan 0 a40 v100")?;
        self.measure("trajectory, field weakening enabled", 600, 10)?;
        self.m.command("d stop")?;
        self.isrs(200)?;
        let target = num(&self.servo()?, "position") + 0.02;
        self.enter_position(&format!("d pos {target} nan 0 a200 v100 j20000"))?;
        self.measure("jerk limited, field weakening enabled", 1500, 10)?;
        self.m.command("d pos nan 100 nan a3000")?;
        self.isrs(20000)?;
        self.measure("field weakening active", 600, 10)
    }

    /// How many cycles can be added to each control interrupt before the
    /// firmware misbehaves, with a host commanding and querying at 1 kHz.
    fn margin(&mut self) -> Res<()> {
        self.conf("servo.default_timeout_s", "nan")?;
        self.field_weakening_on()?;
        // The vendor's dynamometer worst case: a limited trajectory that the
        // motor is given no torque to follow.
        self.conf("servo.default_accel_limit", "40")?;
        self.conf("servo.default_velocity_limit", "100")?;
        self.conf("servo.default_jerk_limit", "20000")?;
        self.enter_position("d pos nan 0 nan")?;
        let period = self.period_cycles();
        let mut extra = 0;
        let isrs = period_isrs(period, 0.05);
        let frame = position_frame(10000.0, 0.0, 0.0, 0.0, 0.0);
        while extra < period {
            self.m.extra_isr_cycles = extra;
            self.m.isr_samples.clear();
            let load = self.run_loaded(isrs, Some((frame.clone(), 170_000)))?;
            let ran = load.isrs as f64 * f64::from(period) / load.total as f64;
            // Status is read from the firmware's own replies, so only with the
            // extra load removed.
            self.m.extra_isr_cycles = 0;
            self.isrs(5)?;
            let s = self.servo()?;
            let (mode, fault) = (num(&s, "mode") as u32, num(&s, "fault") as u32);
            let longest = self.m.isr_samples.iter().map(|s| s.cycles).max().unwrap_or(0);
            let failed = mode != 10 || (fault != 0 && fault < 96) || ran < 0.99;
            println!(
                "{{\"kind\":\"margin\",\"board\":\"{}\",\"arr\":{},\"period_cycles\":{period},\
                 \"extra_cycles\":{extra},\"isr_cycles_max\":{longest},\"rate_kept\":{},\
                 \"background_fraction\":{},\"reply_cycles\":{},\"unanswered\":{},\
                 \"mode\":{mode},\"fault\":{fault},\"failed\":{failed}}}",
                self.board.name(),
                self.arr(),
                js(ran),
                js(load.thread as f64 / load.total as f64),
                stats(load.reply),
                load.unanswered,
            );
            if failed {
                break;
            }
            extra += 100;
        }
        Ok(())
    }

    /// From a complete frame in the receive FIFO to the compare registers.
    fn latency(&mut self) -> Res<()> {
        // A faster current loop than the default 100 Hz only makes the first
        // step in duty large enough to recognise; it does not move it in time.
        const LOOP_HZ: f32 = 400.0;
        self.conf("servo.pid_dq_hz", &LOOP_HZ.to_string())?;
        self.conf("servo.default_timeout_s", "nan")?;
        self.enter_position("d pos nan 0 nan")?;
        self.isrs(300)?;
        let period = u64::from(self.period_cycles());
        let (mut write, mut effect, mut reply) = (vec![], vec![], vec![]);
        let mut missed = 0;
        let torque = 0.4f32;
        // The gaps are spread over 1 to 2 ms with a fixed pseudo random sequence
        // so that they do not beat with the firmware's 1 ms housekeeping.
        let mut random = 12345u64;
        const WINDOW: u64 = 340_000; // 2 ms
        for k in 0..300u64 {
            let ff = if k % 2 == 0 { torque } else { 0.0 };
            random = (random * 1_103_515_245 + 12_345) % (1 << 31);
            self.step_to(self.m.cpu.cycle_count + (random >> 8) % 170_000)?;
            {
                let mut soc = self.m.soc.borrow_mut();
                soc.ccr_log = Some(Vec::new());
                soc.can_tx_log.clear();
                soc.can_tx.clear();
            }
            // A few interrupts beforehand give the level to compare with.
            self.step_to(self.m.cpu.cycle_count + 3 * period)?;
            let sent = self.m.cpu.cycle_count;
            self.send(can_frame(true, position_frame(f32::NAN, 0.0, ff, 1.0, 1.0)));
            self.step_to(sent + WINDOW)?;
            let log = self.m.soc.borrow_mut().ccr_log.take().unwrap();
            let groups: Vec<(u64, [i64; 3])> = log
                .chunks_exact(3)
                .map(|w| (w[2].0, [w[0].2 as i64, w[1].2 as i64, w[2].2 as i64]))
                .collect();
            let i_step = torque / (8.3 / Motor::params().kv);
            let volts = i_step * Motor::params().inductance_h * 2.0 * std::f32::consts::PI * LOOP_HZ;
            let threshold = (0.4 * volts / 24.0 * self.arr() as f32) as i64;
            let found = groups.windows(2).find(|w| {
                w[1].0 > sent
                    && (0..3).any(|i| (w[1].1[i] - w[0].1[i]).abs() > threshold.max(3))
            });
            match found {
                Some(w) => {
                    write.push((w[1].0 - sent) as f64);
                    // Compare values are preloaded: they act at the next
                    // update event, at the top or the bottom of the count.
                    let half = u64::from(self.arr());
                    let top = self.m.soc.borrow().last_trigger();
                    let wait = (top + 1000 * half - w[1].0) % half;
                    effect.push((w[1].0 + wait - sent) as f64);
                }
                None => missed += 1,
            }
            if let Some(at) = self.m.soc.borrow().can_tx_log.first() {
                reply.push((at - sent) as f64);
            }
        }
        let (ccmr1, ccmr2) = {
            let soc = self.m.soc.borrow();
            let base = soc.pwm_timer().unwrap();
            (soc.peek(base + 0x18), soc.peek(base + 0x1c))
        };
        println!(
            "{{\"kind\":\"latency\",\"board\":\"{}\",\"arr\":{},\"period_cycles\":{period},\
             \"frame_to_duty_write\":{},\"frame_to_duty_effect\":{},\"frame_to_reply\":{},\
             \"missed\":{missed},\"ccmr1\":{ccmr1},\"ccmr2\":{ccmr2},\"compare_preload\":{}}}",
            self.board.name(),
            self.arr(),
            stats(write),
            stats(effect),
            stats(reply),
            ccmr1 & 0x808 == 0x808 && ccmr2 & 0x8 == 0x8,
        );
        Ok(())
    }

    fn start_log(&mut self) {
        self.m.soc.borrow_mut().pwm_log = Some(Vec::new());
    }

    fn take_log(&mut self) -> Vec<PwmPeriod> {
        self.m.soc.borrow_mut().pwm_log.take().unwrap_or_default()
    }

    /// Run for a time, noting when the firmware's mode changes. The mode is
    /// asked over CAN every `poll_ms`, as a host would.
    fn watch(&mut self, seconds: f64, poll_ms: f64) -> Res<Vec<(f64, u32, u32)>> {
        let begin = self.m.cpu.cycle_count;
        let mut seen: Vec<(f64, u32, u32)> = Vec::new();
        let end = begin + (seconds * HZ) as u64;
        let step = (poll_ms * 1e-3 * HZ) as u64;
        while self.m.cpu.cycle_count < end {
            let next = self.m.cpu.cycle_count + step;
            self.step_to(next)?;
            let at = (self.m.cpu.cycle_count - begin) as f64 / HZ;
            let (mode, fault) = self.status()?;
            if seen.last().map(|x| (x.1, x.2)) != Some((mode, fault)) {
                seen.push((at, mode, fault));
            }
        }
        Ok(seen)
    }

    /// Query mode and fault with the register protocol; no command is sent.
    fn status(&mut self) -> Res<(u32, u32)> {
        self.m.soc.borrow_mut().can_tx.clear();
        self.send(can_frame(true, vec![0x11, 0x00, 0x11, 0x0f]));
        for _ in 0..3_000_000 {
            if let Some(f) = self.m.soc.borrow().can_tx.first() {
                // Replies: 0x21 register value, for each.
                return Ok((u32::from(f.data[2]), u32::from(f.data[5])));
            }
            self.m.step()?;
        }
        Err("no reply to a status query".into())
    }

    fn report(&mut self, kind: &str, name: &str, fault_at: u64, seen: &[(f64, u32, u32)]) -> Res<()> {
        let log = self.take_log();
        let after: Vec<&PwmPeriod> = log.iter().filter(|p| p.cycle >= fault_at).collect();
        let before = log.iter().filter(|p| p.cycle < fault_at).last().copied();
        let peak = |p: &PwmPeriod| p.current.iter().fold(0f32, |a, b| a.max(b.abs())) as f64;
        let start = before.map_or(0.0, |p| p.position_rev);
        let last = after.last().unwrap();
        // The time at which the bridge is first off.
        let off = after.iter().find(|p| !p.powered).map(|p| (p.cycle - fault_at) as f64 / HZ);
        let tail = &after[after.len() * 9 / 10..];
        let tail_peak = tail.iter().map(|p| peak(p)).fold(0.0, f64::max);
        let tail_torque =
            tail.iter().map(|p| f64::from(p.torque_nm)).sum::<f64>() / tail.len() as f64;
        let stride = (after.len() / 100).max(1);
        let trace: Vec<String> = after
            .iter()
            .step_by(stride)
            .map(|p| {
                format!(
                    "[{:.5},{:.4},{:.4},{:.3},{:.4},{}]",
                    (p.cycle - fault_at) as f64 / HZ,
                    p.position_rev - start,
                    p.velocity_rev_s,
                    peak(p),
                    p.torque_nm,
                    u8::from(p.powered)
                )
            })
            .collect();
        let events: Vec<String> =
            seen.iter().map(|(t, m, f)| format!("[{t:.5},{m},{f}]")).collect();
        println!(
            "{{\"kind\":\"{kind}\",\"board\":\"{}\",\"case\":\"{name}\",\"events_s_mode_fault\":[{}],\
             \"bridge_off_s\":{},\"peak_phase_A\":{},\"tail_peak_phase_A\":{},\"tail_torque_Nm\":{},\
             \"peak_speed_rev_s\":{},\"end_speed_rev_s\":{},\"moved_rev\":{},\"speed_before\":{},\
             \"trace_t_pos_vel_ipk_torque_on\":[{}]}}",
            self.board.name(),
            events.join(","),
            off.map_or("null".into(), js),
            js(after.iter().map(|p| peak(p)).fold(0.0, f64::max)),
            js(tail_peak),
            js(tail_torque),
            js(after.iter().map(|p| f64::from(p.velocity_rev_s.abs())).fold(0.0, f64::max)),
            js(f64::from(last.velocity_rev_s)),
            js(f64::from(last.position_rev - start)),
            js(before.map_or(f64::NAN, |p| f64::from(p.velocity_rev_s))),
            trace.join(",")
        );
        Ok(())
    }

    /// Stop talking to a drive that is turning, or holding a load.
    fn timeout(elf: &str, board: Board, pwm: u32) -> Res<()> {
        for (mode, spin, load) in [
            (12, 5.0f32, 0.0f32), (0, 5.0, 0.0), (10, 5.0, 0.0), (15, 5.0, 0.0),
            (12, 0.0, 0.1), (0, 0.0, 0.1), (10, 0.0, 0.1), (15, 0.0, 0.1),
        ] {
            let mut b = Self::new(elf, board, pwm)?;
            if mode != 12 {
                b.conf("servo.timeout_mode", &mode.to_string())?;
            }
            b.enter_position("d pos nan 0 nan tnan")?;
            b.set_load(load);
            let frame = position_frame(f32::NAN, spin, 0.0, 1.0, 1.0);
            // Commanded at 1 kHz for 0.15 s; the last command starts the clock.
            b.start_log();
            let mut last = 0;
            for _ in 0..150 {
                last = b.m.cpu.cycle_count;
                b.send(can_frame(true, frame.clone()));
                b.step_to(last + 170_000)?;
            }
            let skew = (b.m.cpu.cycle_count - last) as f64 / HZ;
            let seen: Vec<_> =
                b.watch(0.4, 1.0)?.into_iter().map(|(t, m, f)| (t + skew, m, f)).collect();
            b.report("timeout", &format!("timeout_mode {mode}, speed {spin}, load {load}"), last, &seen)?;
        }
        Ok(())
    }

    fn inject_case(
        elf: &str, board: Board, pwm: u32, kind: &str, name: &str, spin: f32, load: f32,
        confs: &[(&str, &str)], seconds: f64, apply: &dyn Fn(&mut Machine),
    ) -> Res<()> {
        let mut b = Self::new(elf, board, pwm)?;
        b.conf("servo.default_timeout_s", "nan")?;
        for (k, v) in confs {
            b.conf(k, v)?;
        }
        b.enter_position("d pos nan 0 nan")?;
        b.set_load(load);
        b.m.command(&format!("d pos nan {spin} nan"))?;
        b.isrs(period_isrs(b.period_cycles(), 0.15))?;
        b.start_log();
        b.isrs(3)?;
        let at = b.m.cpu.cycle_count;
        apply(&mut b.m);
        let seen = b.watch(seconds, 0.5)?;
        b.report(kind, name, at, &seen)
    }

    fn encoder(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let freeze = |m: &mut Machine| {
            let mut soc = m.soc.borrow_mut();
            let word = (soc.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
            soc.inject.encoder = EncoderFault::Frozen(word);
        };
        let set = |fault: EncoderFault| {
            move |m: &mut Machine| m.soc.borrow_mut().inject.encoder = fault
        };
        let quarter = 0.25 / f64::from(Motor::params().pole_pairs);
        let half = 0.5 / f64::from(Motor::params().pole_pairs);
        let guard: &[(&str, &str)] =
            &[("servo.fault_position_error", "0.05"), ("servo.fault_velocity_error", "20")];
        let run = |name: &str, spin: f32, load: f32, confs: &[(&str, &str)],
                       apply: &dyn Fn(&mut Machine)| {
            Self::inject_case(elf, board, pwm, "encoder", name, spin, load, confs, 0.3, apply)
        };
        run("none (control)", 2.0, 0.0, &[], &|_| {})?;
        run("frozen, turning", 2.0, 0.0, &[], &freeze)?;
        run("frozen, holding load", 0.0, 0.1, &[], &freeze)?;
        run("frozen, turning, error limits set", 2.0, 0.0, guard, &freeze)?;
        run("frozen, holding load, error limits set", 0.0, 0.1, guard, &freeze)?;
        run("all ones, turning", 2.0, 0.0, &[], &set(EncoderFault::Stuck(0xffff)))?;
        run("all zeros, turning", 2.0, 0.0, &[], &set(EncoderFault::Stuck(0)))?;
        run("all ones, turning, error limits set", 2.0, 0.0, guard, &set(EncoderFault::Stuck(0xffff)))?;
        run("slipped 90 deg electrical, turning", 2.0, 0.0, &[], &set(EncoderFault::Offset(quarter)))?;
        run("slipped 180 deg electrical, turning", 2.0, 0.0, &[], &set(EncoderFault::Offset(half)))?;
        run("slipped 180 deg electrical, turning, error limits set", 2.0, 0.0, guard, &set(EncoderFault::Offset(half)))
    }

    fn gate(elf: &str, board: Board, pwm: u32) -> Res<()> {
        let run = |name: &str, apply: &dyn Fn(&mut Machine)| {
            Self::inject_case(elf, board, pwm, "gate", name, 2.0, 0.0, &[], 0.1, apply)
        };
        run("SPI lost while running, bridge still works", &|m| {
            m.soc.borrow_mut().inject.gate_miso = Some(true)
        })?;
        run("driver dead while running, nFAULT not asserted", &|m| {
            let mut soc = m.soc.borrow_mut();
            soc.inject.gate_miso = Some(true);
            soc.inject.gate_outputs_dead = true;
        })?;
        run("nFAULT asserted while running", &|m| {
            let mut soc = m.soc.borrow_mut();
            // The bridge is left working so that what turns it off here is the
            // firmware.  The real driver also shuts itself down.
            soc.inject.gate_nfault_low = true;
        })?;
        // Disconnected before the drive is asked to start.
        for (name, level) in [("reads all ones", true), ("reads all zeros", false)] {
            let mut b = Self::new(elf, board, pwm)?;
            b.m.soc.borrow_mut().inject.gate_miso = Some(level);
            b.m.soc.borrow_mut().inject.gate_outputs_dead = true;
            b.m.command("d pos nan 0 nan")?;
            b.start_log();
            b.isrs(3)?;
            let at = b.m.cpu.cycle_count;
            let seen = b.watch(0.05, 0.5)?;
            b.report("gate", &format!("disconnected before enable, SPI {name}"), at, &seen)?;
        }
        Ok(())
    }

    fn info(&mut self) -> Res<()> {
        for channel in ["git", "firmware"] {
            let value = self.m.telemetry(channel)?;
            println!("{{\"kind\":\"info\",\"channel\":\"{channel}\",\"value\":\"{}\"}}",
                format!("{value:?}").replace('\\', "/").replace('"', "'"));
        }
        for key in [
            "servo.pwm_rate_hz", "servo.default_timeout_s", "servo.timeout_mode",
            "servo.timeout_max_torque_Nm", "servo.max_current_A", "servo.fault_position_error",
            "servo.fault_velocity_error", "servo.max_position_slip", "servo.fw.enable",
            "servo.timing_fault", "servo.pid_position.kp", "servo.pid_position.kd",
            "servo.current_sense_ohm", "drv8323_conf.csa_gain", "servo.max_voltage",
            "drv8323_conf.dead_time_ns",
        ] {
            let value = self.m.command(&format!("conf get {key}"))
                .unwrap_or_else(|e| format!("? {e}"));
            println!("{{\"kind\":\"config\",\"board\":\"{}\",\"key\":\"{key}\",\"value\":\"{}\"}}",
                self.board.name(), value.trim().replace('"', "'"));
        }
        Ok(())
    }
}

fn period_isrs(period_cycles: u32, seconds: f64) -> usize {
    (seconds * HZ / f64::from(period_cycles)) as usize
}

fn main() -> Res<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [elf, board, pwm, what] = args.as_slice() else {
        return Err("usage: probe ELF BOARD PWM_HZ timing|margin|latency|timeout|encoder|gate|info".into());
    };
    let board = Board::from_name(board).ok_or("unknown board")?;
    let pwm: u32 = pwm.parse().map_err(|e| format!("{pwm}: {e}"))?;
    match what.as_str() {
        "timing" => Bench::new(elf, board, pwm)?.timing(),
        "margin" => Bench::new(elf, board, pwm)?.margin(),
        "latency" => Bench::new(elf, board, pwm)?.latency(),
        "info" => Bench::new(elf, board, pwm)?.info(),
        "timeout" => Bench::timeout(elf, board, pwm),
        "encoder" => Bench::encoder(elf, board, pwm),
        "gate" => Bench::gate(elf, board, pwm),
        other => Err(format!("unknown measurement {other}")),
    }
}
