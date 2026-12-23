// SPDX-License-Identifier: MIT
//! The parts of an STM32G474 that the stop board's program uses, for the maker's processor model (moteus fw/emulator, Apache-2.0). OUR MODEL, written from RM0440 Rev 9.
//!
//! A signal reaches the program only when its pin, clock and peripheral are set up for it, so a wrong pin number or mode shows as a dead input. The wiring in `ADC_PINS` and `io` is written here a second time, not read from the program.
//! Readings come from a recording, one record a step. NOT modelled: analog errors, bus bit timing and errors, clocks other than their set-up, the filter and polarity of the captures, brown-out of the chip itself.
use std::cell::RefCell;
use std::collections::{HashMap, VecDeque};
use std::rc::Rc;
use zmu_cortex_m::bus::Bus;
use zmu_cortex_m::core::fault::Fault;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Board { Stop }
#[derive(Debug, Clone)]
pub struct CanFrame { pub id: u32, pub extended: bool, pub data: Vec<u8> }

const GPIO: [u32; 5] = [0x4800_0000, 0x4800_0400, 0x4800_0800, 0x4800_0c00, 0x4800_1000];
const TIM1: u32 = 0x4001_2c00;
const TIM2: u32 = 0x4000_0000;
const TIM3: u32 = 0x4000_0400;
const TIM4: u32 = 0x4000_0800;
const TIM6: u32 = 0x4000_1000;
const TIM8: u32 = 0x4001_3400;
const TIM15: u32 = 0x4001_4000;
const TIM16: u32 = 0x4001_4400;
const TIM17: u32 = 0x4001_4800;
const RCC: u32 = 0x4002_1000;
const FLASH_ACR: u32 = 0x4002_2000;
const IWDG: u32 = 0x4000_3000;
const PWR_CR5: u32 = 0x4000_7080;
const RAM: u32 = 0x4000_a400;

const ADC: [u32; 3] = [0x5000_0000, 0x5000_0100, 0x5000_0400];
const CAN: [u32; 3] = [0x4000_6400, 0x4000_6800, 0x4000_6c00];
/// (converter, channel, port, pin, reading): DS12288 Rev 6 table 12. Readings: 0-3 brake current, 4-7 reset lead, 8-11 drive's 3.3 V, 12 branch volts, 13 branch amps, 14 24 V, 15 12 V.
const ADC_PINS: [(usize, u32, usize, u32, usize); 16] = [(0, 6, 2, 0, 0), (0, 7, 2, 1, 1), (0, 8, 2, 2, 2), (0, 9, 2, 3, 3), (0, 15, 1, 0, 12), (0, 12, 1, 1, 13), (1, 5, 2, 4, 4), (1, 11, 2, 5, 5), (1, 17, 0, 4, 6), (1, 13, 0, 5, 7), (1, 12, 1, 2, 14), (1, 14, 1, 11, 15), (2, 4, 4, 7, 8), (2, 6, 4, 8, 9), (2, 2, 4, 9, 10), (2, 14, 4, 10, 11)];
/// (timer, port, pin, alternate function) of the four angle inputs and of the four brake outputs with their channel. DS12288 Rev 6 table 13
const ANGLES: [(u32, usize, u32, u32); 4] = [(TIM3, 2, 6, 2), (TIM4, 1, 6, 2), (TIM1, 0, 8, 6), (TIM8, 0, 15, 2)];
const COILS: [(u32, u32, usize, u32, u32); 4] = [(TIM16, 0, 0, 6, 1), (TIM17, 0, 0, 7, 1), (TIM15, 0, 1, 14, 1), (TIM15, 1, 1, 15, 1)];
/// (port, receive pin, transmit pin, alternate function)
const BUSES: [(usize, u32, u32, u32); 3] = [(0, 11, 12, 9), (1, 12, 13, 9), (1, 3, 4, 11)];
const SIZES: [usize; 16] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64];

#[derive(Default, Clone)]
pub struct Record { pub now: u32, pub adc: [u32; 16], pub pins: u32, pub edge: [(u32, u32); 4], pub angle: [(u32, u32, u32); 4], pub frames: Vec<(u32, u32, Vec<u8>)> }
/// What the pins said at the end of a step: the same order as sb_out, then the cycles and the bus answer.
#[derive(Default, Clone, Debug)]
pub struct Done { pub out: Vec<u8>, pub cycles: u64, pub answer: Option<(u32, Vec<u8>)> }

pub struct Soc {
    pub cycles: u64, pub code_written: bool, pub stall_cycles: u64, pub pwm_count_read: Option<u32>, pub can_tx: Vec<CanFrame>,
    pub tape: Vec<Record>, pub at: usize, pub done: Vec<Done>, pub in_step: bool, begun: u64, pub faults: Vec<String>, pub fed: u64, pub freeze_timer: bool,
    regs: HashMap<u32, u32>, conv: [Option<(u64, u32)>; 3], fifo: [VecDeque<(u32, u32, Vec<u8>)>; 3], waiting: VecDeque<(u32, u32, Vec<u8>)>, bus: usize, stamp: Option<u32>, get: [u32; 3], sent: Option<(u32, Vec<u8>)>, ticks: u64, t6: Option<u64>, watchdog: bool, coil_start: HashMap<u32, u64>, held: HashMap<(u32, u32), (u64, u32)>,
}
impl Soc {
    pub fn new(_: Board) -> Self {
        Soc { cycles: 0, code_written: false, stall_cycles: 0, pwm_count_read: None, can_tx: vec![], tape: vec![], at: 0, done: vec![], in_step: false, begun: 0, faults: vec![], fed: 0, freeze_timer: false, regs: HashMap::new(), conv: [None; 3], fifo: Default::default(), waiting: VecDeque::new(), bus: 0, stamp: None, get: [0; 3], sent: None, ticks: 0, t6: None, watchdog: false, coil_start: HashMap::new(), held: HashMap::new() }
    }
    pub fn set_bus_voltage(&mut self, _: f32) {}
    pub fn attach_motor(&mut self, _: f32) {}
    pub fn can_send(&mut self, _: CanFrame) {}
    pub fn can_rx_empty(&self) -> bool { true }
    pub fn pwm_irq(&self) -> Option<usize> { None }
    pub fn apb_divider(&self) -> u64 { 1 }
    pub fn flash_latency(&self) -> u32 { self.reg(FLASH_ACR) & 15 }
    pub fn load(&mut self, tape: Vec<Record>) { self.tape = tape; self.at = 0; self.next(); }
    pub fn outputs(&self) -> Vec<u8> { self.look_out() }
    /// The processor's own watchdog: 32 kHz / 4 a count (RM 35.4), nominal clock.
    pub fn watchdog_bites(&self) -> bool { self.watchdog && self.cycles - self.fed > (u64::from(self.reg(IWDG + 8)) + 1) * 170_000_000 * 4 / 32_000 }

    fn reg(&self, a: u32) -> u32 { *self.regs.get(&a).unwrap_or(&if a >= GPIO[0] && a < 0x4800_1400 && a & 0x3ff == 0 { if a == GPIO[0] { 0xabff_ffff } else { 0xffff_ffff } } else { 0 }) }
    fn fault(&mut self, s: String) { if self.faults.len() < 20 && !self.faults.contains(&s) { self.faults.push(s); } }
    /// (mode, alternate function) of a pin, when its port has a clock
    fn pin(&self, port: usize, n: u32) -> (u32, u32) {
        if self.reg(RCC + 0x4c) >> port & 1 == 0 { return (3, 0); }
        (self.reg(GPIO[port]) >> (2 * n) & 3, self.reg(GPIO[port] + 0x20 + 4 * (n >> 3)) >> (4 * (n & 7)) & 15)
    }
    fn clocked(&self, base: u32) -> bool {
        let (r, b) = match base { TIM2 => (0x58, 0), TIM3 => (0x58, 1), TIM4 => (0x58, 2), TIM6 => (0x58, 4), TIM1 => (0x60, 11), TIM8 => (0x60, 13), TIM15 => (0x60, 16), TIM16 => (0x60, 17), TIM17 => (0x60, 18), _ => return false };
        self.reg(RCC + r) >> b & 1 != 0 && self.reg(base) & 1 != 0
    }
    /// 170 MHz: 24 MHz crystal, the loop's M and N, half of it, chosen and with the right flash and core voltage settings
    fn full_speed(&self) -> bool { let p = self.reg(RCC + 0xc); let (m, n, r) = ((p >> 4 & 15) + 1, p >> 8 & 127, 2 * ((p >> 25 & 3) + 1)); self.reg(RCC + 8) & 3 == 3 && self.reg(RCC + 8) >> 4 & 15 == 0 && p & 3 == 3 && p >> 24 & 1 == 1 && 24_000_000 / m * n / r == 170_000_000 && self.flash_latency() == 4 && self.reg(PWR_CR5) & 0x100 == 0 }

    fn next(&mut self) { self.waiting = self.tape.get(self.at).map(|r| r.frames.iter().cloned().collect()).unwrap_or_default(); self.bus = self.at % 3; }
    fn fill(&mut self) {
        let k = self.bus; let (port, rx, _, af) = BUSES[k]; let c = CAN[k];
        let timing = self.reg(c + 0x1c); let (sj, br, s1, s2) = (timing >> 25 & 127, (timing >> 16 & 511) + 1, (timing >> 8 & 255) + 1, (timing & 127) + 1); let _ = sj; let rate = 170_000_000 / br / (1 + s1 + s2);
        let fast = self.reg(c + 0x0c); let quick = 170_000_000 / ((fast >> 16 & 31) + 1) / (1 + (fast >> 8 & 31) + 1 + (fast >> 4 & 15) + 1);
        if self.pin(port, rx) != (2, af) || self.reg(c + 0x18) & 1 != 0 || self.reg(c + 0x18) & 0x300 != 0x300 || rate != 1_000_000 || quick != 5_000_000 || self.reg(RCC + 0x58) >> 25 & 1 == 0 || self.reg(RCC + 0x88) >> 24 & 3 != 2 { return; }
        while self.fifo[k].len() < 3 { let Some(f) = self.waiting.pop_front() else { break }; let slot = (self.get[k] + self.fifo[k].len() as u32) % 3; let e = RAM + 0x350 * k as u32 + 0xb0 + 72 * slot;
            let ext = f.0 > 0x7ff; let dlc = SIZES.iter().position(|s| *s >= f.2.len()).unwrap() as u32; let mut d = f.2.clone(); d.resize(SIZES[dlc as usize], 0x50); d.resize(64, 0);
            self.regs.insert(e, if ext { 1 << 30 | f.0 } else { f.0 << 18 }); self.regs.insert(e + 4, dlc << 16 | 3 << 20); for i in 0..16 { self.regs.insert(e + 8 + 4 * i, u32::from_le_bytes(d[4 * i as usize..4 * i as usize + 4].try_into().unwrap())); }
            self.fifo[k].push_back(f); }
    }
    fn look_out(&self) -> Vec<u8> {
        let level = |port: usize, n: u32| u8::from(self.pin(port, n).0 == 1 && self.reg(GPIO[port] + 0x14) >> n & 1 == 1);
        let mut o: Vec<u8> = COILS.iter().map(|&(t, ch, port, n, af)| {
            let (arr, ccr) = (self.reg(t + 0x2c) + 1, self.compare(t, ch)); let on = self.pin(port, n) == (2, af) && self.clocked(t) && self.reg(t + 0x44) >> 15 & 1 == 1 && self.reg(t + 0x20) >> (4 * ch) & 1 == 1 && self.reg(t + 0x18) >> (8 * ch) & 0x73 == 0x60;
            if !on || ccr == 0 { 0 } else if ccr >= arr { 2 } else if (ccr * 3).abs_diff(arr) < 30 { 1 } else { 9 } }).collect();
        for first in [12, 0, 4, 8] { for i in 0..4 { o.push(level(3, first + i)); } }
        for n in 0..5 { o.push(level(4, n)); } o
    }
    /// The compare value the timer works with. With preload (OCxPE, bit 3) a new one waits for the end of the period: RM 31.7.7, 31.8.6.
    fn compare(&self, t: u32, ch: u32) -> u32 {
        let new = self.reg(t + 0x34 + 4 * ch); if self.reg(t + 0x18) >> (8 * ch) & 8 == 0 { return new; }
        let period = u64::from(self.reg(t + 0x28) + 1) * u64::from(self.reg(t + 0x2c) + 1); let turn = |c: u64| c.saturating_sub(self.coil_start.get(&t).copied().unwrap_or(0)) / period;
        match self.held.get(&(t, ch)) { Some(&(at, old)) if turn(at) == turn(self.cycles) => old, _ => new }
    }
    fn finish(&mut self) {
        if !self.waiting.is_empty() || self.fifo.iter().any(|f| !f.is_empty()) { self.fault("frames left when the step began".into()); }
        let d = Done { out: self.look_out(), cycles: self.cycles - self.begun, answer: self.sent.take() }; self.done.push(d); self.in_step = false; self.at += 1; self.next();
    }
    /// How long the program will only wait: nothing on the buses and the next step not due. The replay skips that time.
    pub fn idle(&self) -> u64 { let (Some(t0), false, true) = (self.t6, self.in_step || self.freeze_timer, self.waiting.is_empty() && self.fifo.iter().all(|f| f.is_empty())) else { return 0 }; if self.timer6() == 1 { return 0; }
        let period = u64::from(self.reg(TIM6 + 0x28) + 1) * u64::from(self.reg(TIM6 + 0x2c) + 1); (t0 + (self.ticks + 1) * period).saturating_sub(self.cycles + 300) }
    fn timer6(&self) -> u32 { let Some(t0) = self.t6 else { return 0 }; if self.freeze_timer { return 0; } let period = u64::from(self.reg(TIM6 + 0x28) + 1) * u64::from(self.reg(TIM6 + 0x2c) + 1); u32::from((self.cycles - t0) / period > self.ticks) }

    fn read_reg(&mut self, a: u32) -> u32 {
        let stored = self.reg(a); let rec = self.tape.get(self.at).cloned();
        for k in 0..3 { if a == CAN[k] + 0x90 { if k == self.bus { self.fill(); } if let Some(f) = self.fifo[k].front() { self.stamp = Some(f.1); } return self.fifo[k].len() as u32 | self.get[k] << 8; } if a == CAN[k] + 0xc4 { return 3; } }
        for k in 0..3 { if a == ADC[k] { return self.adc(k).0 | (self.reg(ADC[k] + 8) & 1); } if a == ADC[k] + 0x40 { let (_, v) = self.adc(k); if let (Some(c), Some(v)) = (self.conv[k].as_mut(), v) { c.1 += 1; return v; } return 0; } }
        match a {
            _ if a == TIM6 + 0x10 => self.timer6(),
            _ if a == TIM2 + 0x24 => { if !self.clocked(TIM2) || self.reg(TIM2 + 0x28) != 169 || !self.full_speed() { return 0; } if self.in_step { rec.map_or(0, |r| r.now) } else { self.stamp.unwrap_or(0) } }
            _ if a == TIM2 + 0x10 => rec.map_or(0, |r| (0..4).filter(|&i| self.edge_ok(i)).map(|i| r.edge[i].0 << (i + 1)).sum()),
            _ if (TIM2 + 0x34..TIM2 + 0x44).contains(&a) => { let i = ((a - TIM2 - 0x34) / 4) as usize; if self.edge_ok(i) { rec.map_or(0, |r| r.edge[i].1) } else { 0 } }
            _ if a == GPIO[2] + 0x10 => rec.map_or(0, |r| (0..5).filter(|n| self.pin(2, 7 + n).0 == 0).map(|n| (r.pins >> n & 1) << (7 + n)).sum()),
            _ if a == GPIO[4] + 0x10 => rec.map_or(0, |r| (5..7).filter(|n| self.pin(4, *n).0 == 0).map(|n| (r.pins >> n & 1) << n).sum()),
            _ if a == RCC => stored | (stored >> 16 & 1) << 17 | (stored >> 24 & 1) << 25 | 0x500,
            _ if a == RCC + 8 => (stored & !0xc) | (stored & 3) << 2,
            _ if CAN.iter().any(|c| a == c + 0x18) => stored,
            _ => { for (i, &(t, port, n, af)) in ANGLES.iter().enumerate() {
                    // PWM input, RM 30.4.8: both captures on input 1, opposite edges, counter cleared by the rising one
                    let ok = self.pin(port, n) == (2, af) && self.clocked(t) && self.reg(t + 0x28) == 3 && self.reg(t + 8) == 0x54 && self.reg(t + 0x18) & 0x303 == 0x201 && self.reg(t + 0x20) & 0xff == 0x31;
                    let v = rec.as_ref().map_or((0, 0, 0), |r| r.angle[i]); let v = if ok { v } else { (0, 0, 0) };
                    if a == t + 0x10 { return v.0 * 0x46; } if a == t + 0x34 { return v.1; } if a == t + 0x38 { return v.2; } }
                stored } }
    }
    fn edge_ok(&self, i: usize) -> bool { let i = i as u32; self.pin(0, i) == (2, 1) && self.clocked(TIM2) && self.reg(TIM2 + 0x18 + 4 * (i / 2)) >> (8 * (i % 2)) & 3 == 1 && self.reg(TIM2 + 0x20) >> (4 * i) & 0xb == 0xb && self.reg(TIM2 + 0x2c) == u32::MAX }
    /// (flags, the reading now waiting). A conversion takes the sampling time and 12.5 clocks, RM 21.4.16. An answer that is not fetched before the next one comes is an overrun.
    fn adc(&mut self, k: usize) -> (u32, Option<u32>) {
        let Some((t0, got)) = self.conv[k] else { return (0, None) }; let b = ADC[k]; let seq = u64::from(self.reg(b + 0x30)) | u64::from(self.reg(b + 0x34)) << 32; let len = (seq & 15) as u32 + 1;
        let channel = |i: u32| if i < 4 { (seq >> (6 + 6 * i) & 31) as u32 } else { (seq >> (32 + 6 * (i - 4)) & 31) as u32 };
        let mut t = t0; let mut ready = 0; for i in 0..len { let c = channel(i); let s = if c < 10 { self.reg(b + 0x14) >> (3 * c) } else { self.reg(b + 0x18) >> (3 * (c - 10)) } & 7; t += 4 * [15u64, 19, 25, 37, 60, 105, 260, 653][s as usize]; if t <= self.cycles { ready = i + 1; } }
        if ready > got + 1 { self.fault(format!("converter {} overrun", k + 1)); }
        if got >= ready { return (0, None); } let c = channel(got); let v = ADC_PINS.iter().find(|p| p.0 == k && p.1 == c && self.pin(p.2, p.3).0 == 3).map_or(0, |p| self.tape.get(self.at).map_or(0, |r| r.adc[p.4])); (4, Some(v))
    }
    fn write_reg(&mut self, a: u32, v: u32) {
        for k in 0..3 {
            if a == CAN[k] + 0x94 && !self.fifo[k].is_empty() { if v != self.get[k] { self.fault("wrong frame acknowledged".into()); } self.fifo[k].pop_front(); self.get[k] = (self.get[k] + 1) % 3; }
            if a == CAN[k] + 0xcc { let e = RAM + 0x350 * k as u32 + 0x278; if self.pin(BUSES[k].0, BUSES[k].2) == (2, BUSES[k].3) { let n = SIZES[(self.reg(e + 4) >> 16 & 15) as usize]; let d: Vec<u8> = (0..n as u32).map(|i| (self.reg(e + 8 + (i & !3)) >> (8 * (i & 3))) as u8).collect(); self.sent = Some((self.reg(e) & 0x1fff_ffff, d)); } }
            if a == ADC[k] + 8 { if v & 4 != 0 && self.reg(a) & 1 != 0 && self.reg(ADC[0] + 0x308) >> 16 & 3 == 3 { self.conv[k] = Some((self.cycles, 0)); } self.regs.insert(a, v & !(1 << 31 | 4)); return; }
        }
        if a == TIM6 + 0x10 { if self.timer6() == 1 { self.ticks += 1; if self.at < self.tape.len() && self.full_speed() { self.in_step = true; self.begun = self.cycles; } } return; }
        for (t, ch, ..) in COILS { if a == t && v & 1 == 1 && self.reg(a) & 1 == 0 { self.coil_start.insert(t, self.cycles); } if a == t + 0x34 + 4 * ch && v != self.reg(a) { let old = self.compare(t, ch); self.held.insert((t, ch), (self.cycles, old)); } }
        if a == TIM6 && v & 1 == 1 && self.reg(a) & 1 == 0 { self.t6 = Some(self.cycles); }
        if a == IWDG && v == 0xaaaa { self.fed = self.cycles; if self.in_step { self.finish(); } }
        if a == IWDG && v == 0xcccc { self.watchdog = true; self.fed = self.cycles; }
        self.regs.insert(a, v);
    }
    pub fn tick(&mut self) -> Option<usize> { None }
}
/// Attaches a shared [`Soc`] to the processor's bus.
pub struct SocBus(pub Rc<RefCell<Soc>>);
impl SocBus {
    fn get(&self, a: u32, n: u32) -> u32 { let v = self.0.borrow_mut().read_reg(a & !3) >> (8 * (a & 3)); if n == 4 { v } else { v & ((1 << (8 * n)) - 1) } }
    fn put(&mut self, a: u32, v: u32, n: u32) { let mut s = self.0.borrow_mut(); if n == 4 { s.write_reg(a, v); } else { let sh = 8 * (a & 3); let m = ((1u32 << (8 * n)) - 1) << sh; let old = s.reg(a & !3); s.write_reg(a & !3, (old & !m) | (v << sh & m)); } }
}
impl Bus for SocBus {
    fn read32(&mut self, a: u32) -> Result<u32, Fault> { Ok(self.get(a, 4)) }
    fn read16(&self, a: u32) -> Result<u16, Fault> { Ok(self.get(a, 2) as u16) }
    fn read8(&self, a: u32) -> Result<u8, Fault> { Ok(self.get(a, 1) as u8) }
    fn write32(&mut self, a: u32, v: u32) -> Result<(), Fault> { self.put(a, v, 4); Ok(()) }
    fn write16(&mut self, a: u32, v: u16) -> Result<(), Fault> { self.put(a, v.into(), 2); Ok(()) }
    fn write8(&mut self, a: u32, v: u8) -> Result<(), Fault> { self.put(a, v.into(), 1); Ok(()) }
    fn in_range(&self, a: u32) -> bool { (0x4000_0000..0x4003_0000).contains(&a) || (0x4800_0000..0x4800_2000).contains(&a) || (0x5000_0000..0x5006_1000).contains(&a) }
}
