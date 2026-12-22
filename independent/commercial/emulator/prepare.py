#!/usr/bin/env python3
"""Generate our instrumented emulator crate from the untouched vendor sources.

Copies vendor/moteus/fw/emulator/src/*.rs to build/emu/src and applies the
substitutions below. This file IS the complete list of substitutions: nothing
else differs from the vendor's emulator. Each anchor must occur exactly once,
so an upstream change makes this fail instead of silently misapplying.

The firmware image is never modified. With every injection at its default the
patched emulator must give the same numbers as the vendor's own binary; that is
checked by tests/test_emulator.py.
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
VENDOR = BASE / "vendor/moteus/fw/emulator/src"
OUT = BASE / "build/emu"

SOC = [
    # --- new types -------------------------------------------------------
    ("/// The progress of a hardware triggered conversion.\n",
     '''/// INJECTION (not vendor code). What the on-board encoder returns.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum EncoderFault {
    Healthy,
    /// The angle stops updating: sensor hung, or magnet slipping on the shaft.
    Frozen(u32),
    /// Every transfer returns this 16 bit word: broken or shorted wiring.
    Stuck(u32),
    /// The magnet has moved on the shaft by this fraction of a turn.
    Offset(f64),
}

/// INJECTION (not vendor code).
#[derive(Debug, Clone, Copy)]
pub struct Inject {
    pub encoder: EncoderFault,
    /// Level on the gate driver's MISO when it does not answer.
    pub gate_miso: Option<bool>,
    /// nFAULT held low.
    pub gate_nfault_low: bool,
    /// The bridge no longer switches: all FETs off whatever is commanded.
    pub gate_outputs_dead: bool,
    /// Override of the current sense ADC reading of phases A, B, C.
    pub current_counts: [Option<u32>; 3],
}

impl Default for Inject {
    fn default() -> Self {
        Self {
            encoder: EncoderFault::Healthy,
            gate_miso: None,
            gate_nfault_low: false,
            gate_outputs_dead: false,
            current_counts: [None; 3],
        }
    }
}

/// OBSERVATION (not vendor code). One PWM period of the simulated bridge.
#[derive(Debug, Clone, Copy)]
pub struct PwmPeriod {
    pub cycle: u64,
    pub ccr: [u32; 3],
    pub arr: u32,
    pub powered: bool,
    pub current: [f32; 3],
    pub position_rev: f32,
    pub velocity_rev_s: f32,
    pub torque_nm: f32,
}

/// The progress of a hardware triggered conversion.
'''),
    ("    pwm: Option<PwmTimer>,\n}\n\nimpl Soc {\n",
     '''    pwm: Option<PwmTimer>,
    pub inject: Inject,
    /// Every PWM period, when enabled.
    pub pwm_log: Option<Vec<PwmPeriod>>,
    /// (cycle, register offset, value) of each compare write that changed
    /// the value, when enabled.
    pub ccr_log: Option<Vec<(u64, u32, u32)>>,
    /// When each frame in `can_tx` was handed to the CAN controller.
    pub can_tx_log: Vec<u64>,
    /// When the firmware released each received frame.
    pub can_rx_log: Vec<u64>,
}

impl Soc {
'''),
    ("            pwm: None,\n        }\n    }\n",
     '''            pwm: None,
            inject: Inject::default(),
            pwm_log: None,
            ccr_log: None,
            can_tx_log: Vec::new(),
            can_rx_log: Vec::new(),
        }
    }
'''),
    # --- encoder ----------------------------------------------------------
    ("        let angle = (self.encoder_position().rem_euclid(1.0) * 65536.0) as u32 & 0xffff;\n",
     '''        let turns = match self.inject.encoder {
            EncoderFault::Offset(offset) => self.encoder_position() + offset,
            _ => self.encoder_position(),
        };
        let mut angle = (turns.rem_euclid(1.0) * 65536.0) as u32 & 0xffff;
        match self.inject.encoder {
            EncoderFault::Stuck(raw) => return raw,
            EncoderFault::Frozen(held) => angle = held,
            _ => {}
        }
'''),
    # --- gate driver --------------------------------------------------------
    ("            } else if (base, pin) == self.board.gate_driver().miso && self.gate_driver_selected() {\n",
     '''            } else if (base, pin) == self.board.gate_driver().miso
                && self.inject.gate_miso.is_some()
            {
                self.inject.gate_miso.unwrap()
            } else if (base, pin) == self.board.gate_driver_nfault()
                && self.inject.gate_nfault_low
            {
                false
            } else if base == GPIOA && pin < 3 && (moder >> (2 * pin)) & 3 == 2 {
                // PWM outputs read back through the input register, which is
                // how the firmware notices it sampled too late.  The vendor's
                // emulator always reads them low.
                self.pwm_output_high(pin)
            } else if (base, pin) == self.board.gate_driver().miso && self.gate_driver_selected() {
'''),
    ("    /// The gate driver output enable, which the firmware calls \"hiz\".\n",
     '''    /// The gate driver's fault output (fw/moteus_hw.cc drv8323_fault).
    fn gate_driver_nfault(&self) -> (u32, u32) {
        match self {
            Board::R4 => (GPIOB, 6),
            _ => (GPIOB, 13),
        }
    }

    /// The gate driver output enable, which the firmware calls "hiz".
'''),
    ("    /// Queue a frame for the firmware to receive.\n",
     '''    /// PWM mode 1: high while the count is below the compare value.
    fn pwm_output_high(&self, pin: u32) -> bool {
        let Some(pwm) = self.pwm.as_ref() else {
            return false;
        };
        let half_period = u64::from(self.reg(pwm.base + TIM_ARR)).max(1);
        let phase = (self.cycles - pwm.start_cycle) % (2 * half_period);
        let count = if phase < half_period { phase } else { 2 * half_period - phase };
        count < u64::from(self.reg(pwm.base + [TIM_CCR1, TIM_CCR2, TIM_CCR3][pin as usize]))
    }

    /// Read a register for inspection, without side effects.
    pub fn peek(&self, addr: u32) -> u32 {
        self.reg(addr)
    }

    /// The top of the PWM count: when the most recent sample was triggered.
    pub fn last_trigger(&self) -> u64 {
        self.adc_trigger
    }

    /// Queue a frame for the firmware to receive.
'''),
    ("        let powered = self.reg(power.0 + GPIO_ODR) & (1 << power.1) != 0;\n",
     '''        let powered = self.reg(power.0 + GPIO_ODR) & (1 << power.1) != 0
            && !self.inject.gate_outputs_dead;
'''),
    ('''            counts(state.current_c),
        ];
''', '''            counts(state.current_c),
        ];
        for (reading, forced) in attached.adc_counts.iter_mut().zip(self.inject.current_counts) {
            *reading = forced.unwrap_or(*reading);
        }
        let ccr = [TIM_CCR1, TIM_CCR2, TIM_CCR3].map(|r| self.reg(timer + r));
        let cycle = self.adc_trigger;
        if let Some(log) = self.pwm_log.as_mut() {
            log.push(PwmPeriod {
                cycle,
                ccr,
                arr: half_period as u32,
                powered,
                current: [state.current_a, state.current_b, state.current_c],
                position_rev: state.position_rev,
                velocity_rev_s: state.velocity_rev_s,
                torque_nm: state.torque_nm,
            });
        }
'''),
    # --- logs ---------------------------------------------------------------
    ("        self.can_tx.push(CanFrame {\n",
     "        self.can_tx_log.push(self.cycles);\n        self.can_tx.push(CanFrame {\n"),
    ("                        self.can_rx.pop_front();\n",
     "                        self.can_rx.pop_front();\n"
     "                        self.can_rx_log.push(self.cycles);\n"),
    ("                TIM_SR => value &= self.reg(addr),\n",
     '''                TIM_SR => value &= self.reg(addr),
                offset @ (TIM_CCR1 | TIM_CCR2 | TIM_CCR3) => {
                    let now = self.cycles;
                    if let Some(log) = self.ccr_log.as_mut() {
                        log.push((now, offset, value));
                    }
                }
'''),
]

MACHINE = [
    ("    pub soc: Rc<RefCell<Soc>>,\n    timing: Timing,\n",
     '''    pub soc: Rc<RefCell<Soc>>,
    /// INJECTION (not vendor code). Extra processor cycles spent at the start
    /// of the low priority half of every control interrupt, standing in for an
    /// added algorithm.
    pub extra_isr_cycles: u32,
    /// OBSERVATION. How often the low priority half has started. Unlike
    /// isr_samples this stays right when one interrupt overruns into the next.
    pub control_steps: u64,
    burn: u32,
    entered: bool,
    timing: Timing,
'''),
    ("            soc,\n            timing: Timing::new(timing::Params::default()),\n",
     "            soc,\n            extra_isr_cycles: 0,\n            control_steps: 0,\n"
     "            burn: 0,\n            entered: false,\n"
     "            timing: Timing::new(timing::Params::default()),\n"),
    ("        if self.cpu.sleeping {\n            self.cpu.step_sleep();\n",
     '''        if self.exception_number() == PENDSV && !self.entered {
            let vector = self.cpu.vtor + 4 * PENDSV;
            if self.cpu.read32(vector).map(|v| v & !1) == Ok(pc) {
                self.entered = true;
                self.control_steps += 1;
                self.burn = self.extra_isr_cycles;
            }
        }
        if self.burn > 0 {
            // In small steps, so that no timer event is skipped.
            let cycles = self.burn.min(16);
            self.burn -= cycles;
            self.add_cycles(cycles);
            let irq = {
                let mut soc = self.soc.borrow_mut();
                soc.cycles = self.cpu.cycle_count;
                soc.tick()
            };
            if let Some(n) = irq {
                self.pend_irq(n);
            }
            return Ok(());
        }
        self.entered = false;
        if self.cpu.sleeping {
            self.cpu.step_sleep();
'''),
]


def patch(name, substitutions):
    text = (VENDOR / name).read_text()
    for old, new in substitutions:
        count = text.count(old)
        if count != 1:
            sys.exit(f"{name}: anchor found {count} times, expected 1:\n{old}")
        text = text.replace(old, new)
    return text


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def main():
    for source in VENDOR.glob("*.rs"):
        if source.name == "main.rs":
            # The vendor's own command line, on our patched library, so that the
            # two can be compared output for output.
            write(OUT / "src/bin/emulator.rs", source.read_text())
            continue
        subs = {"soc.rs": SOC, "machine.rs": MACHINE}.get(source.name, [])
        write(OUT / "src" / source.name, patch(source.name, subs))
    for source in (HERE / "crate").rglob("*"):
        if source.is_file():
            relative = source.relative_to(HERE / "crate")
            text = source.read_text()
            if relative.name == "Cargo.toml":
                text = text.replace("../../vendor", str(BASE / "vendor"))
            write(OUT / relative, text)
    shutil.copy(BASE / "vendor/moteus/lib/rust/Cargo.lock", OUT / "vendor-Cargo.lock")
    print(OUT)


if __name__ == "__main__":
    main()
