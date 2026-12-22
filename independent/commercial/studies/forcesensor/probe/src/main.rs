//! A force sensor on the aux port of the UNMODIFIED moteus firmware.
//! SPDX-License-Identifier: Apache-2.0
//!
//!   fsprobe ELF BOARD CASE [key=value ...]      -> one JSON line
//!
//! The contact is a spring on the vendor's motor model: contact torque
//! Tc = K * max(0, theta - theta_c), in N.m at the rotor. The firmware only
//! sees converter counts, serial bytes or bus frames made from Tc.
//! UART and its DMA are modelled HERE (the vendor's emulator has neither):
//! a byte arrives in RAM after its bit time and CNDTR counts down.

use moteus::reader::Value;
use moteus_emulator::motor::Motor;
use moteus_emulator::soc::CanFrame;
use moteus_emulator::{Board, Machine};
use std::collections::{HashMap, VecDeque};
use zmu_cortex_m::bus::Bus;

type Res<T> = Result<T, String>;
const HZ: f64 = 170e6;

fn num(v: &Value, f: &str) -> f64 {
    v.get_path(f).and_then(Value::as_f64).unwrap_or(f64::NAN)
}

struct Rng(u64);
impl Rng {
    fn uniform(&mut self) -> f64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 11) as f64 / (1u64 << 53) as f64
    }
    fn normal(&mut self) -> f64 {
        (-2.0 * (self.uniform() + 1e-300).ln()).sqrt() * (2.0 * std::f64::consts::PI * self.uniform()).cos()
    }
}

/// One UART and its two DMA channels.
struct Uart {
    usart: u32,
    rx: u32,
    tx: u32,
    byte_cycles: u64,
    rx_queue: VecDeque<(u64, u8)>, // when the last bit has arrived
    rx_len: u32,
    rx_on: bool,
    tx_on: bool,
    tx_len: u32,
    tx_next: u64,
    line_free: u64,
    out: Vec<(u64, u8)>,
}

#[derive(Clone, Copy, PartialEq, Debug)]
enum Path {
    Analog,  // amplifier -> aux2 converter pins, sine/cosine source
    Encoder, // small processor answering as an AksIM-2 encoder on the UART
    Serial,  // small processor closing the loop, torque commands on the UART
    Can,     // robot computer closing the loop over the bus
}

struct World {
    k: f64,         // N.m/rad at the rotor
    theta_c: f64,   // rad, where contact starts
    scale: f64,     // "revolutions" per N.m of contact torque
    amp: f64,       // converter counts per N.m
    noise: f64,     // N.m rms per sample at the sensor
    lsb: f64,       // extra converter noise, counts rms per sample
    ts: u64,        // sensor period, cycles
    delay: u64,     // sensor delay, cycles
    bias: i64,      // encoder word at zero force
    fault: bool,    // encoder or helper silent / analog wire open (reads zero)
    history: VecDeque<(u64, f64)>,
    held: f64,      // latest sample available to the controller
    next: u64,
    next_phys: u64,
    rng: Rng,
    log: Vec<(f64, f64, f64, f64)>, // time, Tc, motor torque, rotor speed
    next_log: u64,
}

struct Ctl {
    period: u64,
    delay: u64, // from sensor sample to frame sent
    kp: f64,
    ki: f64,
    integral: f64,
    target: f64,
    next: u64,
    pending: VecDeque<(u64, f64)>,
    max: f64,
    kf: f64,    // force-rate damping, N.m per N.m/s
    w: f64,     // its tracking filter, rad/s
    fs: f64,
    df: f64,
    guard: f64, // below this force for 2 ms: contact is lost, ask for no torque
    armed: bool, // only once force has passed half the target, or it could never approach
    low: u32,
}

struct Rig {
    m: Machine,
    w: World,
    c: Ctl,
    u: Option<Uart>,
    path: Path,
    target: f64,
    next_cmd: u64,
    sent: u64,
}

fn frame(pos: f32, ff: f32, kp: f32, kd: f32, max: f32) -> Vec<u8> {
    // position, velocity, feedforward, kp scale, kd scale, maximum torque: 0x20..0x25
    let mut d = vec![0x01, 0x00, 10, 0x0c, 6, 0x20];
    for x in [pos, 0.0, ff, kp, kd, max] {
        d.extend(x.to_le_bytes());
    }
    d.resize(32, 0x50);
    d
}

impl Rig {
    fn now(&self) -> u64 {
        self.m.cpu.cycle_count
    }
    fn peek(&self, a: u32) -> u32 {
        self.m.soc.borrow().peek(a)
    }
    fn poke(&mut self, a: u32, v: u32) {
        self.m.cpu.write32(a, v).unwrap();
    }

    fn uart(&mut self) {
        let Some(mut u) = self.u.take() else { return };
        let now = self.now();
        // Transmit: single characters written by the firmware.
        let tdr = self.peek(u.usart + 0x28);
        if tdr != 0 {
            self.poke(u.usart + 0x28, 0);
            let at = now.max(u.line_free) + u.byte_cycles;
            u.line_free = at;
            u.out.push((at, tdr as u8));
        }
        let ccr = self.peek(u.tx);
        let on = ccr & 1 != 0;
        if on && !u.tx_on {
            u.tx_len = self.peek(u.tx + 4);
            u.tx_next = now + u.byte_cycles;
        }
        u.tx_on = on;
        if on && now >= u.tx_next {
            let left = self.peek(u.tx + 4);
            if left > 0 {
                let mem = self.peek(u.tx + 12) + (u.tx_len - left);
                let b = self.m.cpu.read8(mem).unwrap();
                u.out.push((now, b));
                self.poke(u.tx + 4, left - 1);
                u.tx_next += u.byte_cycles;
            }
        }
        // Receive: a byte that arrives while the channel is off waits in the port.
        let on = self.peek(u.rx) & 1 != 0;
        if on && !u.rx_on {
            u.rx_len = self.peek(u.rx + 4);
        }
        u.rx_on = on;
        if on && u.rx_queue.front().is_some_and(|b| b.0 <= now) {
            let left = self.peek(u.rx + 4);
            if left > 0 {
                let (_, b) = u.rx_queue.pop_front().unwrap();
                let mem = self.peek(u.rx + 12) + (u.rx_len - left);
                self.m.cpu.write8(mem, b).unwrap();
                self.poke(u.rx + 4, left - 1);
            }
        }
        self.u = Some(u);
    }

    fn uart_send(&mut self, data: &[u8], start: u64) -> u64 {
        let u = self.u.as_mut().unwrap();
        let mut at = start.max(u.rx_queue.back().map_or(0, |b| b.0));
        for b in data {
            at += u.byte_cycles;
            u.rx_queue.push_back((at, *b));
        }
        at
    }

    fn physics(&mut self) {
        let now = self.now();
        let s = {
            let mut soc = self.m.soc.borrow_mut();
            let motor = soc.motor().unwrap();
            let s = motor.state();
            let th = f64::from(s.position_rev) * 2.0 * std::f64::consts::PI;
            let tc = self.w.k * (th - self.w.theta_c).max(0.0);
            motor.load_nm = -tc as f32;
            self.w.history.push_back((now, tc));
            s
        };
        let tc = self.w.history.back().unwrap().1;
        while self.w.history.len() > 1 && self.w.history[1].0 + self.w.delay <= now {
            self.w.history.pop_front();
        }
        if now >= self.w.next {
            self.w.next += self.w.ts;
            let n = self.w.rng.normal();
            self.w.held = self.w.history[0].1 + self.w.noise * n;
            if self.path == Path::Analog {
                // aux2 A is ADC2 channel 10, aux2 B is ADC1 channel 10
                // (fw/moteus_controller.cc:471,474); both first in their queue.
                let e = self.w.lsb * self.w.rng.normal();
                let e2 = self.w.lsb * self.w.rng.normal();
                let counts = if self.w.fault { 0.0 } else { 2048.0 + self.w.amp * self.w.held + e };
                self.poke(0x5000_0180, counts.round().clamp(0.0, 4095.0) as u32);
                self.poke(0x5000_0080, (3072.0 + e2).round() as u32);
            }
        }
        if now >= self.w.next_log {
            self.w.next_log += 8500; // 50 us
            self.w.log.push((
                now as f64 / HZ, tc, f64::from(s.torque_nm), f64::from(s.velocity_rev_s)));
        }
    }

    fn control(&mut self) {
        let now = self.now();
        match self.path {
            Path::Analog | Path::Encoder => {
                if now >= self.next_cmd {
                    self.next_cmd = now + 1_700_000; // the host only repeats every 10 ms
                    // converter: y = atan(amp * Tc / 1024) / 2 pi. encoder: linear.
                    let y = if self.path == Path::Analog {
                        (self.w.amp * self.target / 1024.0).atan() / (2.0 * std::f64::consts::PI)
                    } else {
                        self.w.scale * self.target
                    };
                    let f = frame(y as f32, self.target as f32, 1.0, 1.0, self.c.max as f32);
                    self.m.soc.borrow_mut().can_send(CanFrame { id: 1, extended: false, data: f });
                }
            }
            Path::Serial | Path::Can => {
                if now >= self.c.next {
                    self.c.next += self.c.period;
                    let f = self.w.held;
                    let dt = self.c.period as f64 / HZ;
                    // exact critically damped tracker, as studies/forcesensor/model.py
                    self.c.fs += self.c.df * dt;
                    let (er, d) = (f - self.c.fs, (-self.c.w * dt).exp());
                    self.c.fs += (1.0 - d * d) * er;
                    self.c.df += (1.0 - d) * (1.0 - d) * er / dt;
                    let e = self.c.target - if self.c.kf > 0.0 { self.c.fs } else { f };
                    self.c.integral = (self.c.integral + self.c.ki * e * dt).clamp(-self.c.max, self.c.max);
                    let ff = (self.c.target + self.c.kp * e + self.c.integral - self.c.kf * self.c.df).clamp(-self.c.max, self.c.max);
                    self.c.armed |= f > 0.5 * self.c.target;
                    self.c.low = if self.c.armed && f < self.c.guard { self.c.low + 1 } else { 0 };
                    let ff = if f64::from(self.c.low) * dt > 0.002 { self.c.integral = 0.0; 0.0 } else { ff };
                    self.c.pending.push_back((now + self.c.delay, ff));
                }
                // fault on these paths: whoever closes the loop stops talking
                if !self.w.fault && self.c.pending.front().is_some_and(|p| p.0 <= now) {
                    let (_, ff) = self.c.pending.pop_front().unwrap();
                    self.torque(ff);
                }
            }
        }
        if self.path == Path::Encoder {
            // Answer each 'd' with 'd', 22 bit value, status; 3 us turnaround.
            let value = ((self.w.scale * self.w.held * 4194304.0).round() as i64 + self.w.bias).rem_euclid(4194304) as u32;
            let asked = {
                let u = self.u.as_mut().unwrap();
                match u.out.first() {
                    Some(&(at, b)) if at <= now => { u.out.remove(0); Some((at, b)) }
                    _ => None,
                }
            };
            if let Some((at, b'd')) = asked {
                if !self.w.fault {
                    let v = value << 2 | 2; // error bit is active low
                    let r = [b'd', (v >> 16) as u8, (v >> 8) as u8, v as u8, 0, 0];
                    self.uart_send(&r, at + 510);
                    self.sent += 1;
                }
            }
        }
    }

    fn torque(&mut self, ff: f64) {
        if self.path == Path::Can {
            let f = frame(f32::NAN, ff as f32, 0.0, 1.0, self.c.max as f32);
            self.m.soc.borrow_mut().can_send(CanFrame { id: 1, extended: false, data: f });
        } else {
            // mode 10; position = none (int8 minimum); feedforward as a float.
            // servo.pid_position.kp is zero in this set-up.
            let mut d = vec![0x01, 0x00, 0x0a, 0x01, 0x20, 0x80, 0x0d, 0x22];
            d.extend((ff as f32).to_le_bytes());
            let hex: String = d.iter().map(|b| format!("{b:02x}")).collect();
            let line = format!("can send 1 {hex}\n");
            let start = self.now();
            self.uart_send(line.as_bytes(), start);
        }
        self.sent += 1;
    }

    fn run(&mut self, seconds: f64) -> Res<()> {
        let stop = self.now() + (seconds * HZ) as u64;
        while self.now() < stop {
            self.m.step()?;
            if self.u.is_some() {
                self.uart();
            }
            if self.now() >= self.w.next_phys {
                self.w.next_phys = self.now() + 500;
                self.physics();
                self.control();
            }
        }
        Ok(())
    }

    fn servo(&mut self) -> Res<Value> {
        // Costs a few ms of simulated time without the hooks, so only at the end.
        self.m.telemetry("servo_stats")
    }
}

fn boot(elf: &str, board: Board) -> Res<Machine> {
    let image = std::fs::read(elf).map_err(|e| format!("{elf}: {e}"))?;
    let mut m = Machine::new(&image, board)?;
    m.run_isrs(100, 50_000_000)?;
    m.attach_motor()?;
    m.soc.borrow_mut().adc_values.insert((0x5000_0500, 0xff), 862); // 30 C, as emulator/README.md
    let p = Motor::params();
    for (k, v) in [
        ("motor.poles", format!("{}", 2 * p.pole_pairs)),
        ("motor.resistance_ohm", p.resistance_ohm.to_string()),
        ("motor.inductance_d_H", p.inductance_h.to_string()),
        ("motor.inductance_q_H", p.inductance_h.to_string()),
        ("motor.Kv", p.kv.to_string()),
        ("servopos.position_min", "nan".into()),
        ("servopos.position_max", "nan".into()),
        ("servo.pid_dq_hz", "1000".into()),
        ("servo.default_velocity_limit", "nan".into()),
        ("servo.default_accel_limit", "nan".into()),
    ] {
        m.command(&format!("conf set {k} {v}"))?;
    }
    Ok(m)
}

/// Which sensor connections does the firmware accept on which connector?
fn pins(elf: &str, board: Board) -> Res<()> {
    let sets: [(&str, u32, &[(&str, &str)]); 9] = [
        ("analog in, aux2 A B C", 2, &[("pins.0.mode", "16"), ("pins.1.mode", "16"), ("pins.2.mode", "16")]),
        ("sine and cosine, aux2 A B", 2, &[("pins.0.mode", "8"), ("pins.1.mode", "9"), ("sine_cosine.enabled", "1")]),
        ("AksIM-2 serial, aux2 C D", 2, &[("pins.2.mode", "3"), ("pins.3.mode", "3"), ("uart.mode", "1")]),
        ("AksIM-2 serial, aux1 D E", 1, &[("pins.3.mode", "3"), ("pins.4.mode", "3"), ("uart.mode", "1")]),
        ("external AS5047 SPI, aux2 A B C, select D", 2, &[("pins.0.mode", "1"), ("pins.1.mode", "1"), ("pins.2.mode", "1"), ("pins.3.mode", "2"), ("spi.mode", "2")]),
        ("I2C AS5600, aux2 B C", 2, &[("pins.1.mode", "13"), ("pins.2.mode", "13"), ("i2c.devices.0.type", "2")]),
        ("I2C AS5600, aux1 D E", 1, &[("pins.3.mode", "13"), ("pins.4.mode", "13"), ("i2c.devices.0.type", "2")]),
        ("BiSS-C, aux2 A C", 2, &[("pins.2.mode", "18"), ("pins.0.mode", "18"), ("bissc.enabled", "1")]),
        ("analog in, aux1 D E", 1, &[("pins.3.mode", "16"), ("pins.4.mode", "16")]),
    ];
    let mut out = vec![];
    for (name, aux, set) in sets {
        let mut m = boot(elf, board)?;
        m.command(&format!("conf set aux{aux}.uart.mode 0"))?;
        for (k, v) in set {
            m.command(&format!("conf set aux{aux}.{k} {v}"))?;
        }
        let s = m.telemetry(&format!("aux{aux}"))?;
        out.push(format!("{{\"set\":\"{name}\",\"error\":{}}}", num(&s, "error")));
    }
    println!("{{\"case\":\"pins\",\"board\":\"{}\",\"sets\":[{}]}}", board.name(), out.join(","));
    Ok(())
}

fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().collect();
    let board = Board::from_name(&a[2]).ok_or("board")?;
    let case = a[3].as_str();
    if case == "pins" {
        return pins(&a[1], board);
    }
    let mut p: HashMap<String, f64> = HashMap::new();
    for kv in &a[4..] {
        let (k, v) = kv.split_once('=').ok_or("key=value")?;
        p.insert(k.into(), v.parse().map_err(|e| format!("{kv}: {e}"))?);
    }
    let g = |k: &str, d: f64| p.get(k).copied().unwrap_or(d);
    let path = match g("path", 0.0) as u32 { 0 => Path::Analog, 1 => Path::Encoder, 2 => Path::Serial, _ => Path::Can };
    let k = g("k", 1.39);
    let j = 5.6e-5;
    // Design rule, all paths: closed-loop natural frequency f and damping z on
    // J s^2 + K = 0 with gain kp' on torque error and kd' on speed.
    let (f, z) = (g("f", 60.0), g("z", 0.8));
    let wn = 2.0 * std::f64::consts::PI * f;
    let kp = (j * wn * wn / k - 1.0).max(0.0);
    let kd = 2.0 * z * wn * j; // N.m per rad/s of rotor
    let ki = g("ki", 0.25) * wn * (1.0 + kp); // per second
    let amp = g("amp", 4000.0); // counts per N.m
    let scale = g("scale", 0.5);
    let max = g("max", 0.5);
    let mut m = boot(&a[1], board)?;
    let two_pi = 2.0 * std::f64::consts::PI;
    // Helper and bus only: share of the damping made in the drive from real rotor speed.
    // The rest comes from how fast the force changes, worked out by the helper or host.
    let share = g("share", 1.0);
    // revolutions of "position" per N.m of contact
    let s = match path { Path::Analog => amp / 1024.0 / two_pi, _ => scale };
    if path == Path::Analog && g("dead", 0.0) == 0.0 {
        // A real amplifier is alive before the drive is configured; dead=1 shows what happens if not.
        m.cpu.write32(0x5000_0180, 2048).unwrap();
        m.cpu.write32(0x5000_0080, 3072).unwrap();
    }
    let mut set: Vec<(&str, String)> = vec![];
    let aux1_uart = matches!(board, Board::N1 | Board::X1);
    let baud = g("baud", 3_000_000.0);
    let mut uart = None;
    if matches!(path, Path::Encoder | Path::Serial) {
        // Default control UART pins (docs/integration/uart.md), USART2 or USART1;
        // DMA channels from fw/moteus_controller.cc:511,525.
        let (usart, rx, tx) = if aux1_uart {
            (0x4000_4400, 0x4002_0058, 0x4002_006c)
        } else {
            (0x4001_3800, 0x4002_041c, 0x4002_0430)
        };
        uart = Some(Uart { usart, rx, tx, byte_cycles: (HZ * 10.0 / baud) as u64, rx_queue: VecDeque::new(),
            rx_len: 0, rx_on: false, tx_on: false, tx_len: 0, tx_next: 0, line_free: 0, out: vec![] });
    }
    let port = if aux1_uart { "aux1" } else { "aux2" };
    let (baud_key, poll_key, mode_key) =
        (format!("{port}.uart.baud_rate"), format!("{port}.uart.poll_rate_us"), format!("{port}.uart.mode"));
    let (pd, pi, pp);
    match path {
        Path::Analog => {
            for (key, v) in [("aux2.pins.0.mode", "8"), ("aux2.pins.1.mode", "9"), ("aux2.sine_cosine.enabled", "1"),
                ("aux2.sine_cosine.common", "2048"), ("motor_position.sources.1.aux_number", "2"),
                ("motor_position.sources.1.type", "6"), ("motor_position.sources.1.offset", "32768")] {
                set.push((key, v.into()));
            }
        }
        Path::Encoder => {
            set.push((&baud_key, format!("{baud}")));
            set.push((&poll_key, format!("{}", g("poll", 100.0))));
            set.push((&mode_key, "1".into()));
            set.push(("motor_position.sources.1.aux_number", if aux1_uart { "1" } else { "2" }.into()));
            set.push(("motor_position.sources.1.type", "2".into()));
            // Zero force is an eighth of a turn: the firmware distrusts an all-zero word.
            set.push(("motor_position.sources.1.offset", format!("{}", -g("bias", 524288.0))));
        }
        Path::Serial => set.push((&baud_key, format!("{baud}"))),
        Path::Can => {}
    }
    if matches!(path, Path::Analog | Path::Encoder) {
        set.push(("motor_position.sources.1.reference", "1".into()));
        set.push(("motor_position.sources.1.pll_filter_hz", format!("{}", g("pll", 1500.0))));
        set.push(("motor_position.output.source", "1".into()));
        // torque per revolution of reading; dTc/dt = K * speed carries the damping
        pp = kp / s;
        pi = ki / s;
        pd = kd / (k * s);
    } else {
        pp = 0.0;
        pi = 0.0;
        pd = kd * two_pi * share; // the drive damps rotor speed itself, per rev/s
    }
    for (key, v) in [("servo.pid_position.kp", pp), ("servo.pid_position.ki", pi), ("servo.pid_position.kd", pd),
        ("servo.pid_position.ilimit", max)] {
        set.push((key, format!("{v}")));
    }
    if p.contains_key("trip") {
        set.push(("servo.fault_position_error", format!("{}", g("trip", 0.0) * s)));
    }
    let soc_seed = (g("seed", 1.0) as u64).wrapping_mul(0x9e37_79b9_7f4a_7c15) | 1;
    for (key, v) in &set {
        m.command(&format!("conf set {key} {v}"))?;
    }
    let us = |x: f64| (x * 1e-6 * HZ) as u64;
    let now = m.cpu.cycle_count;
    let target = g("start", 0.03);
    let mut r = Rig {
        m, u: uart, path, target, next_cmd: now + us(30_000.0), sent: 0,
        w: World { k: k * g("stiff", 1.0), theta_c: 0.0, scale, amp, noise: g("noise", 0.0), lsb: g("lsb", 0.65), ts: us(g("ts", 33.3)).max(1),
            delay: us(g("sdelay", 0.0)), bias: g("bias", 524288.0) as i64, fault: false, history: VecDeque::new(), held: 0.0, next: now, next_phys: now,
            rng: Rng(soc_seed), log: vec![], next_log: now },
        c: Ctl { period: us(g("period", 500.0)), delay: us(g("cdelay", 50.0)), kp, ki, integral: 0.0, target,
            next: now + us(30_000.0), pending: VecDeque::new(), max,
            kf: (1.0 - share) * kd / k, w: two_pi * g("fpll", 2500.0) / 2.48, fs: 0.0, df: 0.0,
            guard: g("guard", 0.0), armed: g("armed", 0.0) > 0.0, low: 0 },
    };
    // Encoders become valid, then the loop starts at 30 ms and settles.
    r.run(0.03 + g("settle", 0.15))?;
    let t0 = r.now() as f64 / HZ;
    let mut extra = String::new();
    match case {
        "latency" => {
            // Serial or bus torque steps against a held loop: last byte or
            // frame to the first change of the switch timing registers.
            r.c.next = u64::MAX;
            r.next_cmd = u64::MAX;
            r.c.pending.clear();
            r.w.k = 0.0;
            r.w.theta_c = 1e9;
            r.run(0.005)?;
            let (mut v, mut wire, mut missed) = (vec![], vec![], 0);
            for i in 0..g("n", 100.0) as usize {
                let gap = 0.001 + 0.001 * r.w.rng.uniform();
                r.run(gap)?;
                r.m.soc.borrow_mut().ccr_log = Some(vec![]);
                r.run(0.0001)?;
                let begin = r.now();
                r.torque(if i % 2 == 0 { 0.3 } else { -0.3 });
                let last = r.u.as_ref().map_or(begin, |u| u.rx_queue.back().map_or(begin, |b| b.0));
                r.run(0.0015)?;
                let log = r.m.soc.borrow_mut().ccr_log.take().unwrap();
                let grp: Vec<(u64, [i64; 3])> = log.chunks_exact(3)
                    .map(|w| (w[2].0, [w[0].2 as i64, w[1].2 as i64, w[2].2 as i64])).collect();
                let hit = grp.windows(2).find(|w| w[1].0 > last && (0..3).any(|q| (w[1].1[q] - w[0].1[q]).abs() > 25));
                match hit { Some(w) => v.push((w[1].0 - last) as f64 / 170.0), None => missed += 1 }
                wire.push((last - begin) as f64 / 170.0);
            }
            v.sort_by(f64::total_cmp);
            let q = |x: f64| v.get(((v.len().max(1) - 1) as f64 * x).round() as usize).copied().unwrap_or(-1.0);
            extra = format!(",\"n\":{},\"missed\":{missed},\"wire_us\":{:.1},\"us_p50\":{:.1},\"us_p90\":{:.1},\"us_max\":{:.1}",
                v.len(), wire[0], q(0.5), q(0.9), q(1.0));
        }
        "hold" => r.run(g("time", 0.3))?,
        "step" => {
            r.target = g("to", 0.06);
            r.c.target = r.target;
            r.next_cmd = r.now();
            r.run(g("time", 0.1))?;
        }
        "push" => {
            // The object moves toward the pad by this many rad of rotor in 1 ms.
            let d = g("move", 0.02);
            for _ in 0..100 {
                r.w.theta_c -= d / 100.0;
                r.run(1e-5)?;
            }
            r.run(g("time", 0.1))?;
        }
        "loss" => {
            r.w.k = 0.0;
            r.run(g("time", 0.1))?;
        }
        "fault" => {
            r.w.fault = true;
            r.run(g("time", 0.4))?;
        }
        _ => return Err("case".into()),
    }
    let sent = r.sent;
    let st = r.servo()?;
    let mp = r.m.telemetry("motor_position")?;
    let seen = format!("[{},{},{},{}]", num(&mp, "error"), num(&mp, "sources.1.raw"), num(&mp, "sources.1.filtered_value"), num(&mp, "position"));
    let rows: Vec<String> = r.w.log.iter().filter(|x| x.0 >= t0 - 0.02)
        .map(|x| format!("[{:.6},{:.6e},{:.5e},{:.4}]", x.0 - t0, x.1, x.2, x.3)).collect();
    let args: Vec<String> = a[4..].iter().map(|x| format!("\"{x}\"")).collect();
    println!("{{\"case\":\"{case}\",\"board\":\"{}\",\"path\":\"{path:?}\",\"args\":[{}],\"kp\":{kp:.4},\"sent\":{sent},\
        \"mode\":{},\"fault\":{},\"timer\":{}{extra},\"source\":{seen},\"log\":[{}]}}",
        board.name(), args.join(","), num(&st, "mode"), num(&st, "fault"), num(&st, "final_timer"), rows.join(","));
    Ok(())
}
