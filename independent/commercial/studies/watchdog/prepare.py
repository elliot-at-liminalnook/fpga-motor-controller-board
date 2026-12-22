#!/usr/bin/env python3
"""Generate build/watchdog/emu: the emulator of ../../firmware/prepare.py plus the watchdogs, timer 6, one kind of
DMA request, flash busy times, chip reset and stuck processors. This file is the complete list of differences.
With nothing injected the output is byte-identical (tests/test_watchdog.py). Page numbers: RM0440 Rev 9.
SPDX: Apache-2.0
"""
import importlib.util, pathlib, shutil, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = BASE / 'build/watchdog/emu'
spec = importlib.util.spec_from_file_location('firmware_prepare', BASE / 'firmware/prepare.py')
fw = importlib.util.module_from_spec(spec); spec.loader.exec_module(fw); base = fw.base

SOC = [
    ("impl Soc {\n    pub fn new(board: Board) -> Self {", '''/// ADDED (not vendor code). What the chip has for stopping a stuck program.
#[derive(Debug, Clone)]
pub struct Watchdogs {
    /// The independent watchdog's oscillator, 29.5 to 34 kHz (DS12288 Rev 6 p. 122).
    pub lsi_hz: f64,
    /// Where the free running prescalers are, as nobody aligns them. ASSUMPTION for the
    /// IWDG; stated for the WWDG (p. 1566, 36.3.3).
    pub lsi_phase: f64,
    pub apb_phase: u64,
    pub erase_s: f64,
    /// A stopped main clock also stops timers, the WWDG and the bus.
    iwdg_unlocked: bool,
    iwdg_busy_until: u64,
    iwdg_expiry: Option<u64>,
    wwdg_expiry: Option<u64>,
    wwdg_loaded: (u64, u32),
    tim6_start: u64,
    pub flash_busy_until: u64,
    /// The bank which is being erased or written. The firmware only writes to the last page, so it says so.
    pub flash_busy_bank2: bool,
    /// Leave those stops out, to prepare a drive.
    pub no_flash_stalls: bool,
    /// Let a constant which is still in the data cache be read without waiting.
    pub cache_helps: bool,
    /// How often, and for how many cycles in all and at most, a read of that bank stopped the processor.
    pub flash_stalls: u64,
    pub flash_stalled: u64,
    pub longest_flash_stall: u64,
    /// Words written with the data cache on, which can corrupt it (ES0430 Rev 10 section 2.2.2).
    pub cached_writes: u64,
    /// The first of them: address of the instruction, address read, exception number.
    pub first_flash_stall: Option<(u32, u32, u32)>,
    /// (cycle, level) of the gate driver's "all off" input.
    pub gate_log: Vec<(u64, bool)>,
    /// The driver's outputs are off for certain 400 us after ENABLE falls (SLVSDJ3D p. 51).
    enable_low: Option<u64>,
    asleep: bool,
    pub feeds: u64,
    pub last_feed: u64,
    pub longest_feed_gap: u64,
    pub reset_request: Option<&'static str>,
    /// (memory address, peripheral address) for the machine to copy.
    pub dma: Vec<(u32, u32)>,
    /// Flash offsets of pages to blank, and of all those blanked.
    pub erase: Vec<u32>,
    pub erased: Vec<u32>,
    coasted_to: u64,
}

impl Default for Watchdogs {
    fn default() -> Self {
        Self {
            lsi_hz: 32000.0, lsi_phase: 0.0, apb_phase: 0, erase_s: 24.47e-3,
            iwdg_unlocked: false, iwdg_busy_until: 0, iwdg_expiry: None,
            wwdg_expiry: None, wwdg_loaded: (0, 0x7f), tim6_start: 0, flash_busy_until: 0,
            flash_busy_bank2: false, no_flash_stalls: false, cache_helps: false, flash_stalls: 0, flash_stalled: 0, longest_flash_stall: 0, first_flash_stall: None, cached_writes: 0,
            gate_log: Vec::new(), enable_low: None, asleep: false, feeds: 0, last_feed: 0, longest_feed_gap: 0,
            reset_request: None, dma: Vec::new(), erase: Vec::new(), erased: Vec::new(), coasted_to: 0,
        }
    }
}

const IWDG: u32 = 0x4000_3000;
const WWDG: u32 = 0x4000_2c00;
const TIM6: u32 = 0x4000_1000;
const FLASH_SR: u32 = 0x4002_2010;
const FLASH_CR: u32 = 0x4002_2014;
const FLASH_OPTR: u32 = 0x4002_2020;
/// Reset value (p. 130) and what ST delivers (p. 111): caches on, two banks. The reset value has one wait
/// state; the vendor's emulator starts with none, which stays, so that its timing report stays the same.
const FLASH_AT_RESET: [(u32, u32); 2] = [(FLASH_ACR, 0x0004_0600), (FLASH_OPTR, 0xffef_f8aa)];
const PWR_CR1: u32 = 0x4000_7000;
const TAMP_BKP: std::ops::Range<u32> = 0x4000_2500..0x4000_2580;
const RCC_AHB1ENR: u32 = 0x4002_1048;
const RCC_APB1ENR1: u32 = 0x4002_1058;

impl Watchdogs {
    pub fn armed(&self) -> bool {
        self.iwdg_expiry.is_some() || self.wwdg_expiry.is_some()
    }
}

impl Soc {
    fn clocked(&self, register: u32, bit: u32) -> bool {
        self.reg(register) & (1 << bit) != 0
    }

    /// From reload to reset: RLR + 1 periods of the prescaled clock at most, one less at least
    /// (p. 1561 and DS12288 table of timeouts: 0.125 ms for RLR = 0 at 32 kHz).
    fn iwdg_reload(&mut self) {
        let prescale = f64::from(4u32 << self.reg(IWDG + 4).min(6));
        let hz = self.wd.lsi_hz;
        let now = self.cycles as f64 / CORE_HZ as f64 * hz + self.wd.lsi_phase;
        let last = (now / prescale).floor() + f64::from(self.wd_rlr() + 1);
        self.wd.iwdg_expiry =
            Some(((last * prescale - self.wd.lsi_phase) / hz * CORE_HZ as f64).ceil() as u64);
    }

    fn wd_rlr(&self) -> u32 {
        *self.regs.get(&(IWDG + 8)).unwrap_or(&0xfff)
    }

    fn wwdg_tick(&self) -> u64 {
        4096 * self.apb_divider() << ((self.reg(WWDG + 4) >> 11) & 7)
    }

    fn wwdg_count(&self) -> u32 {
        let (at, value) = self.wd.wwdg_loaded;
        let p = self.wwdg_tick();
        let ticks = (self.cycles + self.wd.apb_phase) / p - (at + self.wd.apb_phase) / p;
        (value & 0x7f).saturating_sub(ticks as u32)
    }

    fn wwdg_write(&mut self, value: u32) {
        if !self.clocked(RCC_APB1ENR1, 11) {
            return;
        }
        let window = *self.regs.get(&(WWDG + 4)).unwrap_or(&0x7f) & 0x7f;
        let active = self.wd.wwdg_expiry.is_some();
        if active && self.wwdg_count() > window {
            self.wd.reset_request = Some("WWDG early");
        }
        if !active && value & 0x80 == 0 {
            return;
        }
        if value & 0x40 == 0 {
            self.wd.reset_request = Some("WWDG");
        }
        self.wd.wwdg_loaded = (self.cycles, value & 0x7f);
        let p = self.wwdg_tick();
        let last = (self.cycles + self.wd.apb_phase) / p + u64::from((value & 0x7f).saturating_sub(0x3f));
        self.wd.wwdg_expiry = Some(last * p - self.wd.apb_phase);
    }

    fn fed(&mut self) {
        if self.wd.feeds > 0 {
            self.wd.longest_feed_gap = self.wd.longest_feed_gap.max(self.cycles - self.wd.last_feed);
        }
        self.wd.feeds += 1;
        self.wd.last_feed = self.cycles;
    }

    fn tim6_period(&self) -> u64 {
        (u64::from(self.reg(TIM6 + TIM_ARR)) + 1) * (u64::from(self.reg(TIM6 + TIM_PSC)) + 1)
    }

    /// Everything here that acts by itself.
    fn watchdog_tick(&mut self) {
        let now = self.cycles;
        if !self.wd.asleep && self.wd.enable_low.is_some_and(|t| now >= t + 68_000) {
            if self.gate_on() {
                self.wd.gate_log.push((now, false));
            }
            self.wd.asleep = true;
        }
        if self.wd.iwdg_expiry.is_some_and(|t| now >= t) {
            self.wd.reset_request = Some("IWDG");
        }
        if self.wd.wwdg_expiry.is_some_and(|t| now >= t) {
            self.wd.reset_request = Some("WWDG");
        }
        if self.reg(TIM6 + TIM_CR1) & 1 != 0 && self.clocked(RCC_APB1ENR1, 4) {
            let end = self.wd.tim6_start + self.tim6_period();
            if now >= end {
                self.wd.tim6_start = end;
                *self.regs.entry(TIM6 + TIM_SR).or_insert(0) |= 1;
                if self.reg(TIM6 + TIM_DIER) & 0x100 != 0 && self.clocked(RCC_AHB1ENR, 2) {
                    // DMAMUX request 8 is TIM6_UP (p. 420).
                    for i in 0..16u32 {
                        let dma = 0x4002_0000 + 0x400 * (i / 8) + 8 + 20 * (i % 8);
                        if self.reg(0x4002_0800 + 4 * i) & 0x7f == 8
                            && self.clocked(RCC_AHB1ENR, i / 8)
                            && self.reg(dma) & 0x11 == 0x11
                            && self.reg(dma + 4) & 0xffff != 0
                        {
                            self.wd.dma.push((self.reg(dma + 12), self.reg(dma + 8)));
                            if self.reg(dma) & 0x20 == 0 {
                                *self.regs.get_mut(&(dma + 4)).unwrap() -= 1;
                            }
                        }
                    }
                }
            }
        }
        if self.pwm.is_none() && self.wd.coasted_to != 0 {
            // After a reset no timer runs, so nothing else moves the motor. (Before the first
            // start the vendor's emulator does not move it either.)
            const STEP: u64 = 5667;
            if self.wd.coasted_to + 2 * STEP < self.adc_trigger {
                self.wd.coasted_to = self.adc_trigger;
            }
            while self.wd.coasted_to + STEP <= now {
                self.wd.coasted_to += STEP;
                if let Some(a) = self.motor.as_mut() {
                    a.motor.step_hiz(STEP as f32 / CORE_HZ as f32);
                }
            }
        }
    }

    /// Whether the flash instruction and data caches are on.
    pub fn flash_caches(&self) -> (bool, bool) {
        let acr = self.reg(FLASH_ACR);
        (acr & (1 << 9) != 0, acr & (1 << 10) != 0)
    }

    pub fn dma_write(&mut self, address: u32, value: u32) {
        self.write_reg(address, value);
    }

    pub fn gate_on(&self) -> bool {
        let p = self.board.gate_driver_power();
        self.reg(p.0 + GPIO_ODR) & (1 << p.1) != 0 && !self.wd.asleep
    }

    pub fn levels(&self) -> [bool; 3] {
        [self.pwm_output_high(0), self.pwm_output_high(2), self.pwm_output_high(1)]
    }

    /// The main clock stops: every output stays at the level it had, and only the IWDG goes on.
    /// Returns (seconds until it resets the chip, or `most`; largest phase current; levels).
    pub fn stop_clock(&mut self, most: f64) -> (f64, f32, [bool; 3]) {
        let begin = self.cycles;
        let pin = self.levels();
        let on = self.gate_on();
        let step = 170u64;
        let mut peak = 0f32;
        let end = begin + (most * CORE_HZ as f64) as u64;
        while self.cycles < end && !self.wd.iwdg_expiry.is_some_and(|t| self.cycles >= t) {
            self.cycles += step;
            let v = self.bus_voltage;
            let mean = pin.iter().filter(|x| **x).count() as f32 / 3.0;
            let m = &mut self.motor.as_mut().unwrap().motor;
            if on {
                m.step(1e-6, pin.map(|x| (f32::from(u8::from(x)) - mean) * v));
            } else {
                m.step_hiz(1e-6);
            }
            let s = m.state();
            peak = peak.max(s.current_a.abs()).max(s.current_b.abs()).max(s.current_c.abs());
        }
        ((self.cycles - begin) as f64 / CORE_HZ as f64, peak, pin)
    }

    /// Every register returns to its reset value, so every pin floats and the pull-downs on
    /// the driver's inputs turn it off. Kept: RAM, backup registers, why it was reset (p. 327).
    pub fn system_reset(&mut self, cause: &str) {
        let flag = match cause {
            "IWDG" => 29,
            "software" => 28,
            _ => 30,
        };
        let flags = self.reg(RCC_CSR) & 0xfe00_0000 | 1 << flag | 1 << 26;
        if self.gate_on() {
            self.wd.gate_log.push((self.cycles, false));
        }
        self.regs.retain(|a, _| TAMP_BKP.contains(a) || *a == RCC_BDCR);
        self.regs.insert(RCC_CSR, flags);
        self.regs.extend(FLASH_AT_RESET);
        self.wd = Watchdogs {
            lsi_hz: self.wd.lsi_hz, lsi_phase: self.wd.lsi_phase, apb_phase: self.wd.apb_phase,
            erase_s: self.wd.erase_s, gate_log: std::mem::take(&mut self.wd.gate_log),
            longest_feed_gap: self.wd.longest_feed_gap, coasted_to: self.cycles,
            flash_stalls: self.wd.flash_stalls, flash_stalled: self.wd.flash_stalled,
            longest_flash_stall: self.wd.longest_flash_stall, first_flash_stall: self.wd.first_flash_stall,
            erased: std::mem::take(&mut self.wd.erased),
            ..Default::default()
        };
        self.pwm = None;
        self.can_rx.clear();
        self.can_rx_loaded = false;
        self.cordic_results.clear();
        self.adc_state.clear();
        self.spi_rx.clear();
        self.spi_tx.clear();
        self.gate_driver_spi = GateDriverSpi::default();
        self.gate_driver_regs = GATE_DRIVER_RESET;
        self.code_written = true;
    }
}

impl Soc {
    pub fn new(board: Board) -> Self {'''),
    ("            && !self.inject.gate_outputs_dead;\n", "            && !self.inject.gate_outputs_dead\n            && !self.wd.asleep;\n"),
    ("    pub can_rx_log: Vec<u64>,\n}\n", "    pub can_rx_log: Vec<u64>,\n    pub wd: Watchdogs,\n}\n"),
    ("            can_rx_log: Vec::new(),\n        }\n", "            can_rx_log: Vec::new(),\n            wd: Watchdogs::default(),\n        }\n"),
    ("            regs: HashMap::new(),\n", "            regs: HashMap::from(FLASH_AT_RESET),\n"),
    ("    pub fn tick(&mut self) -> Option<usize> {\n", "    pub fn tick(&mut self) -> Option<usize> {\n        self.watchdog_tick();\n"),
    ("        if self.board == Board::R5 {\n            // The expander is write only", '''        if let Some(level) = edge(self.board.gate_driver_power()) {
            if !self.wd.asleep {
                self.wd.gate_log.push((self.cycles, level));
            }
        }
        // fw/moteus_hw.cc: drv8323_enable.
        let enable = if self.board == Board::R4 { (GPIOA, 3) } else { (GPIOC, 14) };
        match edge(enable) {
            Some(true) => (self.wd.enable_low, self.wd.asleep) = (None, false),
            Some(false) => self.wd.enable_low = Some(self.cycles),
            None => {}
        }
        if self.board == Board::R5 {
            // The expander is write only'''),
    ("    fn read_reg(&mut self, addr: u32) -> u32 {\n        self.accesses += 1;\n        let stored = self.reg(addr);\n",
     '''    fn read_reg(&mut self, addr: u32) -> u32 {
        self.accesses += 1;
        let stored = self.reg(addr);
        if addr == TIM6 + TIM_CNT && self.reg(TIM6 + TIM_CR1) & 1 != 0 {
            return ((self.cycles - self.wd.tim6_start) / (u64::from(self.reg(TIM6 + TIM_PSC)) + 1)) as u32;
        }
        match addr {
            // An update "takes up to five cycles" of this clock (p. 1562), once it has started
            // (DS12288 Rev 6 p. 122: 130 us at most).
            a if a == IWDG + 12 => return if self.cycles < self.wd.iwdg_busy_until { 3 } else { 0 },
            WWDG => return self.wwdg_count() | if self.wd.wwdg_expiry.is_some() { 0x80 } else { 0 },
            FLASH_SR => {
                return stored & !(1 << 16)
                    | if self.cycles < self.wd.flash_busy_until { 1 << 16 } else { 0 }
            }
            _ => {}
        }
'''),
    ("        self.accesses += 1;\n        let mut value = value;\n", '''        self.accesses += 1;
        let mut value = value;
        match addr {
            IWDG => {
                self.wd.iwdg_unlocked = value == 0x5555;
                if value == 0xcccc && self.wd.iwdg_expiry.is_none() {
                    self.wd.iwdg_busy_until = self.cycles + (130e-6 * CORE_HZ as f64) as u64;
                    self.iwdg_reload();
                } else if value == 0xaaaa && self.wd.iwdg_expiry.is_some() {
                    self.iwdg_reload();
                    self.fed();
                }
                return;
            }
            a if (IWDG..IWDG + 0x14).contains(&a) => {
                if self.wd.iwdg_unlocked && a != IWDG + 12 {
                    self.regs.insert(a, value);
                    let update = (5.0 / self.wd.lsi_hz * CORE_HZ as f64) as u64;
                    self.wd.iwdg_busy_until = self.wd.iwdg_busy_until.max(self.cycles) + update;
                }
                return;
            }
            WWDG => {
                self.wwdg_write(value);
                return;
            }
            a if a == TIM6 + TIM_CNT => {
                self.wd.tim6_start =
                    self.cycles - u64::from(value) * (u64::from(self.reg(TIM6 + TIM_PSC)) + 1);
            }
            a if a == TIM6 + TIM_CR1 && value & 1 != 0 && self.reg(a) & 1 == 0 => {
                self.wd.tim6_start = self.cycles;
            }
            RCC_CSR => {
                // The flags are read only, and RMVF (bit 23) clears them.
                let flags = if value & (1 << 23) != 0 { 0 } else { self.reg(addr) & 0xfe00_0000 };
                value = value & 0x007f_ffff | flags;
            }
            a if TAMP_BKP.contains(&a) && self.reg(PWR_CR1) & (1 << 8) == 0 => return,
            FLASH_CR => {
                let old = self.reg(addr);
                if value & (1 << 16) != 0 && value & 2 != 0 {
                    let page = (value >> 3) & 0x7f | if value & (1 << 11) != 0 { 0x80 } else { 0 };
                    self.wd.erase.push(page * 0x800);
                    self.wd.erased.push(page * 0x800);
                    self.wd.flash_busy_bank2 = page >= 0x80;
                    self.wd.flash_busy_until = self.cycles + (self.wd.erase_s * CORE_HZ as f64) as u64;
                    value &= !(1 << 16);
                } else if value & 1 != 0 && old & 1 == 0 {
                    // One 64 bit word: 83.35 us at most (DS12288 Rev 6 p. 124).
                    self.wd.flash_busy_until = self.cycles + (83.35e-6 * CORE_HZ as f64) as u64;
                    self.wd.flash_busy_bank2 = true;
                    self.wd.cached_writes += u64::from(self.flash_caches().1);
                }
            }
            _ => {}
        }
'''),
]

MACHINE = [
    ("    pub control_steps: u64,\n", '''    pub control_steps: u64,
    /// INJECTION. Where the program is stuck.
    pub stuck: Stuck,
    /// Let the firmware's own error handlers run instead of stopping here.
    pub handlers: bool,
    /// (cycle, cause) of every reset.
    pub resets: Vec<(u64, &'static str)>,
    spin: u32,
'''),
    ("            control_steps: 0,\n", '''            control_steps: 0,
            stuck: Stuck::No,
            handlers: false,
            resets: Vec::new(),
            // A branch to itself somewhere in the image.
            spin: FLASH_BASE + 2 * flash.chunks_exact(2).position(|w| w == [0xfe, 0xe7]).unwrap_or(0) as u32,
'''),
    ("pub struct Machine {\n", '''/// INJECTION (not vendor code).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Stuck {
    No,
    /// The main loop spins; interrupts still run.
    Main,
    /// The same with interrupts disabled.
    MainMasked,
    /// The control calculation (PendSV) spins.
    Control,
    /// The timer handler, which nothing can interrupt, spins.
    Timer,
    /// The core has locked up: no instruction runs, the peripherals go on.
    Lockup,
}

use std::sync::atomic::Ordering::Relaxed;

pub struct Machine {
'''),
    ("    /// Execute one instruction.  An error is returned if the firmware\n    /// faults or reports a fatal error.\n    pub fn step(&mut self) -> Result<(), String> {\n",
     '''    /// ADDED. One instruction of `step_core`, and what is around it.
    pub fn step(&mut self) -> Result<(), String> {
        let exception = self.exception_number();
        let here = match self.stuck {
            Stuck::No => false,
            Stuck::Main | Stuck::MainMasked => exception == 0,
            Stuck::Control => exception == PENDSV,
            Stuck::Timer => {
                exception != 0
                    && Some(exception) == self.soc.borrow().pwm_irq().map(|n| n as u32 + 16)
            }
            Stuck::Lockup => {
                self.cpu.cycle_count += 16;
                let mut soc = self.soc.borrow_mut();
                soc.cycles = self.cpu.cycle_count;
                soc.tick();
                drop(soc);
                return self.after();
            }
        };
        if here && self.cpu.get_itstate() & 0xf == 0 {
            if self.stuck == Stuck::MainMasked {
                self.cpu.mask_interrupts();
            }
            self.cpu.set_pc(self.spin);
        }
        let pc = self.cpu.get_pc();
        zmu_cortex_m::memory::flash::LAST_READ.store(0, Relaxed);
        let caches = self.soc.borrow().flash_caches();
        self.timing.flash_caches(caches.0, caches.1);
        self.step_core()?;
        self.flash_stall(pc, exception);
        self.after()
    }

    /// "Any attempt to read the same flash memory bank stalls the bus" during an erase or a write
    /// (p. 103). ASSUMED: the processor then does nothing else, as it has no other way to go on, and
    /// neither cache helps unless `cache_helps` is set. Interrupts wait, the peripherals go on. The read counts as done just before.
    fn flash_stall(&mut self, pc: u32, exception: u32) {
        let until = {
            let wd = &self.soc.borrow().wd;
            if self.cpu.cycle_count >= wd.flash_busy_until || wd.no_flash_stalls { return; }
            let read = zmu_cortex_m::memory::flash::LAST_READ.load(Relaxed);
            let bank = |a: u32| if wd.flash_busy_bank2 { a >> 18 == 0x0804_0000 >> 18 } else { a >> 18 == FLASH_BASE >> 18 };
            let cached = wd.cache_helps && self.timing.data_cache_hit;
            if !bank(pc) && !(read != 0 && bank(read) && !cached) { return; }
            wd.flash_busy_until
        };
        let begin = self.cpu.cycle_count;
        {
            let read = zmu_cortex_m::memory::flash::LAST_READ.load(Relaxed);
            self.soc.borrow_mut().wd.first_flash_stall.get_or_insert((pc, read, exception));
        }
        while self.cpu.cycle_count < until && self.soc.borrow().wd.reset_request.is_none() {
            self.cpu.cycle_count += 16;
            let (irq, dma) = {
                let mut soc = self.soc.borrow_mut();
                soc.cycles = self.cpu.cycle_count;
                (soc.tick(), std::mem::take(&mut soc.wd.dma))
            };
            if let Some(n) = irq { self.pend_irq(n); }
            for (from, to) in dma {
                if let Ok(value) = self.cpu.read32(from) { self.soc.borrow_mut().dma_write(to, value); }
            }
        }
        let took = self.cpu.cycle_count - begin;
        let wd = &mut self.soc.borrow_mut().wd;
        wd.flash_stalls += 1;
        wd.flash_stalled += took;
        wd.longest_flash_stall = wd.longest_flash_stall.max(took);
    }

    fn after(&mut self) -> Result<(), String> {
        let (dma, erase, cause) = {
            let wd = &mut self.soc.borrow_mut().wd;
            if wd.dma.is_empty() && wd.erase.is_empty() && wd.reset_request.is_none() && self.cpu.aircr & 4 == 0 {
                return Ok(());
            }
            (std::mem::take(&mut wd.dma), std::mem::take(&mut wd.erase), wd.reset_request.take())
        };
        for (from, to) in dma {
            let value = self.cpu.read32(from).map_err(|e| format!("DMA read {from:08x}: {e}"))?;
            self.soc.borrow_mut().dma_write(to, value);
        }
        for offset in erase {
            self.cpu.flash_blank(offset as usize, 0x800);
        }
        let software = self.cpu.aircr & 4 != 0;
        if let Some(cause) = cause.or(software.then_some("software")) {
            self.system_reset(cause)?;
        }
        Ok(())
    }

    pub fn system_reset(&mut self, cause: &'static str) -> Result<(), String> {
        let mut flash = vec![0u8; FLASH_SIZE];
        for (i, word) in flash.chunks_exact_mut(4).enumerate() {
            let w = self.cpu.read32(FLASH_BASE + 4 * i as u32).map_err(|e| e.to_string())?;
            word.copy_from_slice(&w.to_le_bytes());
        }
        self.resets.push((self.cpu.cycle_count, cause));
        self.soc.borrow_mut().system_reset(cause);
        let mut cpu = Processor::new();
        cpu.device(Some(Box::new(SocBus(self.soc.clone()))));
        cpu.memory_map(Some(MemoryMapConfig::new(FLASH_BASE, 0, FLASH_SIZE)));
        cpu.fault_trap_mode(self.cpu.get_fault_trap_mode());
        cpu.flash_memory(FLASH_SIZE, &flash);
        cpu.cache_instructions();
        // The reset pulse lasts at least 20 us.
        cpu.cycle_count = self.cpu.cycle_count + 3400;
        cpu.instruction_count = self.cpu.instruction_count;
        self.cpu = cpu;
        self.timing = Timing::new(timing::Params::default());
        self.apb_half_speed = false;
        self.decode_cache.clear();
        self.last_exception = 0;
        self.isr_start = None;
        self.stuck = Stuck::No;
        self.burn = 0;
        self.entered = false;
        self.cpu.reset().map_err(|e| format!("reset: {e}"))?;
        self.cpu.running = true;
        Ok(())
    }

    /// Let hard faults, assertions and fatal errors run the firmware's own handlers.
    pub fn use_handlers(&mut self) {
        self.handlers = true;
        self.cpu.fault_trap_mode(FaultTrapMode::none());
    }

    /// Continue at an address where there is nothing, for a hard fault.
    pub fn jump_nowhere(&mut self) {
        self.cpu.set_pc(0x6000_0000);
    }

    /// Execute one instruction.  An error is returned if the firmware
    /// faults or reports a fatal error.
    fn step_core(&mut self) -> Result<(), String> {
'''),
    ("        if Some(pc) == self.error_addr {\n", "        if Some(pc) == self.error_addr && !self.handlers {\n"),
    ("        if self.assert_addrs.contains(&pc) {\n", "        if self.assert_addrs.contains(&pc) && !self.handlers {\n"),
    ("        if Some(pc) == self.die_addr {\n", "        if Some(pc) == self.die_addr && !self.handlers {\n"),
]

TIMING = [
    ("impl Timing {\n", '''impl Timing {
    /// ADDED. ST's erase routine turns the caches off; then every read waits.
    pub fn flash_caches(&mut self, instruction: bool, data: bool) {
        if !instruction { self.icache.lines.clear(); }
        if !data { self.dcache.lines.clear(); }
    }

'''),
    ("    icache: LineCache,\n    dcache: LineCache,\n", "    icache: LineCache,\n    dcache: LineCache,\n    pub data_cache_hit: bool,\n"),
    ("            dcache,\n", "            dcache,\n            data_cache_hit: false,\n"),
    ("        if reads_flash && !self.dcache.access(e.data_address) {\n", "        self.data_cache_hit = reads_flash && self.dcache.access(e.data_address);\n        if reads_flash && !self.data_cache_hit {\n"),
]

CPU = {
    'lib.rs': [("    /// Configure flash memory\n", '''    /// ADDED. As CPSID i.
    pub fn mask_interrupts(&mut self) {
        self.primask = true;
        self.execution_priority =
            crate::core::exception::ExceptionHandling::get_execution_priority(self);
    }

    /// ADDED. As CPSIE i.
    pub fn unmask_interrupts(&mut self) {
        self.primask = false;
        self.execution_priority =
            crate::core::exception::ExceptionHandling::get_execution_priority(self);
    }

    /// ADDED. Erase part of flash.
    pub fn flash_blank(&mut self, offset: usize, size: usize) {
        self.code.blank(offset, size);
    }

    /// Configure flash memory
''')],
    'memory/flash.rs': [
        ("impl FlashMemory {\n", '''/// ADDED. The last address read as data.
pub static LAST_READ: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);

fn note(a: usize) {
    LAST_READ.store(0x0800_0000 | a as u32, std::sync::atomic::Ordering::Relaxed);
}

impl FlashMemory {
'''),
        ("        let a = addr as usize;\n        Ok(self.data[a])\n", "        let a = addr as usize;\n        note(a);\n        Ok(self.data[a])\n"),
        ("        let a = addr as usize;\n\n", "        let a = addr as usize;\n        note(a);\n"),
        ("        let a = addr as usize;\n        Ok(u32", "        let a = addr as usize;\n        note(a);\n        Ok(u32"),
        ("    /// Get the length\n", '''    /// ADDED. Erase.
    pub fn blank(&mut self, offset: usize, size: usize) {
        self.data[offset..offset + size].fill(0xff);
    }

    fn program(&mut self, addr: u32, value: &[u8]) {
        for (d, v) in self.data[addr as usize..].iter_mut().zip(value) {
            *d &= v;
        }
    }

    /// Get the length
'''),
        ("    fn write32(&mut self, _addr: u32, _value: u32) -> Result<(), Fault> {\n        Err(Fault::DAccViol)\n", "    fn write32(&mut self, addr: u32, value: u32) -> Result<(), Fault> {\n        self.program(addr, &value.to_le_bytes());\n        Ok(())\n"),
    ],
    'bus/mod.rs': [("self.aircr = 0xFA05_0000 | (value & 0x0700);", "self.aircr = 0xFA05_0000 | (value & 0x0704);")],
}


def main():
    for source in base.VENDOR.glob('*.rs'):
        name = source.name
        if name == 'main.rs':
            base.write(OUT / 'src/bin/emulator.rs', source.read_text()); continue
        t = base.patch(name, {'soc.rs': base.SOC, 'machine.rs': base.MACHINE}.get(name, []))
        t = fw.apply(name, t, {'soc.rs': fw.SOC, 'motor.rs': fw.MOTOR}.get(name, []))
        base.write(OUT / 'src' / name, fw.apply(name, t, {'soc.rs': SOC, 'machine.rs': MACHINE, 'timing.rs': TIMING}.get(name, [])))
    cpu = base.VENDOR.parent / 'zmu_cortex_m'
    for source in cpu.rglob('*'):
        if source.is_file():
            r = str(source.relative_to(cpu)); t = source.read_text()
            base.write(OUT.parent / 'zmu_cortex_m' / r, fw.apply(r, t, CPU.get(r.removeprefix('src/'), [])))
    crate = BASE / 'emulator/crate'
    toml = (crate / 'Cargo.toml').read_text().replace('../../vendor/moteus/fw/emulator/zmu_cortex_m', str(OUT.parent / 'zmu_cortex_m')).replace('../../vendor', str(BASE / 'vendor'))
    base.write(OUT / 'Cargo.toml', toml); base.write(OUT / 'build.rs', (crate / 'build.rs').read_text())
    probe = fw.apply('probe.rs', (crate / 'src/bin/probe.rs').read_text(), [('fn main() -> Res<()> {', '#[allow(dead_code)]\nfn first_main() -> Res<()> {')])
    ours = fw.apply('wd.rs', (HERE / 'wd.rs').read_text(), [('        other => Err(format!("unknown measurement {other}")),\n', '''        // listing COMMAND_US LINES [hard]
        "listing" => Bench::new(&a[0], board, pwm)?.listing(progress, num(5)?, &a[6], a.len() > 7),
        other => Err(format!("unknown measurement {other}")),
''')])
    base.write(OUT / 'src/bin/wd.rs', probe + ours + (HERE / 'listing.rs').read_text())
    shutil.copy(crate / 'Cargo.lock', OUT / 'Cargo.lock')


if __name__ == '__main__': main()
