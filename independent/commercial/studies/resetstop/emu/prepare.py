#!/usr/bin/env python3
"""Make build/resetstop/emu: our instrumented copy of the vendor's emulator (emulator/prepare.py) plus a reset pin.

This file and emulator/prepare.py together are the complete list of substitutions. The firmware image is not changed.
What is OURS and not the vendor's: what silicon does in reset (RM0440 p. 348: pins let go), the driver chip going to sleep
40 us after its enable falls, flash writes being kept, and the chip starting on its 16 MHz clock. SPDX: Apache-2.0
"""
import importlib.util, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[2]
spec = importlib.util.spec_from_file_location('emuprep', BASE / 'emulator/prepare.py'); base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
OUT = BASE / 'build/resetstop/emu'

SOC = base.SOC + [
    ("    /// The gate driver output enable, which the firmware calls \"hiz\".\n",
     '''    /// The gate driver's ENABLE (fw/moteus_hw.cc drv8323_enable).
    fn gate_driver_enable(&self) -> (u32, u32) {
        match self {
            Board::R4 => (GPIOA, 3),
            _ => (GPIOC, 14),
        }
    }

    /// The gate driver output enable, which the firmware calls "hiz".
'''),
    ("    /// Read a register for inspection, without side effects.\n",
     '''    /// OURS. A pin that is an output and high. Anything else is pulled low by
    /// the driver chip's own 100 k resistor.
    fn drives_high(&self, pin: (u32, u32)) -> bool {
        (self.reg(pin.0 + GPIO_MODER) >> (2 * pin.1)) & 3 == 1 && self.reg(pin.0 + GPIO_ODR) & (1 << pin.1) != 0
            && self.regs.contains_key(&(pin.0 + GPIO_MODER))
    }

    /// OURS. (enable high, all-off released, any PWM input able to go high,
    /// driver's PWM mode field: 0 is six-input mode, 1 is three-input mode).
    pub fn bridge(&self) -> (bool, bool, bool, u32) {
        let moder = self.regs.get(&(GPIOA + GPIO_MODER)).copied().unwrap_or(0xffff_ffff);
        let mut pwm = false;
        for pin in 0..3 {
            pwm |= match (moder >> (2 * pin)) & 3 {
                1 => self.reg(GPIOA + GPIO_ODR) & (1 << pin) != 0,
                2 => self.pwm.as_ref().is_some_and(|p| self.reg(p.base + [TIM_CCR1, TIM_CCR2, TIM_CCR3][pin]) != 0),
                _ => false,
            };
        }
        (self.drives_high(self.board.gate_driver_enable()), self.drives_high(self.board.gate_driver_power()), pwm,
         (self.gate_driver_regs[2] >> 5) & 3)
    }

    /// OURS. What the firmware last wrote to one of the driver chip's registers.
    pub fn driver_register(&self, n: usize) -> u32 {
        self.gate_driver_regs[n]
    }

    /// OURS. The driver forgets its settings when it goes to sleep.
    pub fn gate_driver_sleep(&mut self) {
        self.gate_driver_regs = GATE_DRIVER_RESET;
    }

    /// OURS. Everything outside the chip survives a reset of the chip.
    pub fn carry(&mut self, old: &mut Soc) {
        self.cycles = old.cycles;
        self.motor = old.motor.take();
        self.adc_values = std::mem::take(&mut old.adc_values);
        self.bus_voltage = old.bus_voltage;
        self.inject = old.inject;
        self.pwm_log = old.pwm_log.take();
    }

    /// OURS. Let the motor turn with every transistor off for this long.
    pub fn coast(&mut self, cycles: u64) {
        self.cycles += cycles;
        if let Some(m) = self.motor.as_mut() {
            m.motor.step_hiz(cycles as f32 / CORE_HZ as f32);
        }
    }

    /// Read a register for inspection, without side effects.
'''),
]
MACHINE = base.MACHINE + [
    ("pub struct Machine {\n", '''pub struct Machine {
    /// OURS. Flash contents, so that saved settings survive a reset.
    pub flash: Vec<u8>,
    pub image: Vec<u8>,
    pub which: Option<Board>,
'''),
    ("        Self {\n            cpu,\n", "        Self {\n            flash: flash.to_vec(),\n            image: Vec::new(),\n            which: None,\n            cpu,\n"),
    ("        let mut result = Self::with_flash(&flash, elf, board);\n        result\n",
     "        let mut result = Self::with_flash(&flash, elf, board);\n        result.image = image.to_vec();\n        result.which = Some(board);\n        result\n"),
    ("    fn read_cstr(&mut self, mut addr: u32) -> String {\n", '''    /// OURS. What NRST does: a new processor, the same flash, the same motor.
    /// RAM is cleared, which silicon does not promise.
    pub fn system_reset(&mut self) -> Result<(), String> {
        let board = self.which.ok_or("no board")?;
        let mut fresh = Self::with_flash(&self.flash, Elf::parse(&self.image)?, board);
        fresh.image = std::mem::take(&mut self.image);
        fresh.which = Some(board);
        fresh.soc.borrow_mut().carry(&mut self.soc.borrow_mut());
        fresh.cpu.reset().map_err(|fault| format!("reset: {fault}"))?;
        fresh.cpu.cycle_count = fresh.soc.borrow().cycles;
        fresh.cpu.running = true;
        *self = fresh;
        Ok(())
    }

    /// OURS. The vendor's emulator has no flash controller. Take the two HAL
    /// calls that change flash and do what they document.
    fn flash_call(&mut self, pc: u32) -> bool {
        let last_page = FLASH_SIZE - 0x1000;
        if Some(pc) == self.elf.function("HAL_FLASHEx_Erase") {
            self.flash[last_page..].fill(0xff);
            let _ = self.cpu.write32(self.cpu.r0_12[1], 0xffff_ffff);
        } else if Some(pc) == self.elf.function("HAL_FLASH_Program") {
            let at = (self.cpu.r0_12[1] - FLASH_BASE) as usize;
            self.flash[at..at + 4].copy_from_slice(&self.cpu.r0_12[2].to_le_bytes());
            self.flash[at + 4..at + 8].copy_from_slice(&self.cpu.r0_12[3].to_le_bytes());
        } else {
            return false;
        }
        self.cpu.r0_12[0] = 0;
        let back = self.cpu.lr & !1;
        self.cpu.set_pc(back);
        true
    }

    fn read_cstr(&mut self, mut addr: u32) -> String {
'''),
    ("        if Some(pc) == self.error_addr {\n", "        if self.watch_flash && self.flash_call(pc) {\n            return Ok(());\n        }\n        if Some(pc) == self.error_addr {\n"),
    ("    pub which: Option<Board>,\n", "    pub which: Option<Board>,\n    pub watch_flash: bool,\n"),
    ("            which: None,\n", "            which: None,\n            watch_flash: false,\n"),
]


def main():
    for f in base.VENDOR.glob('*.rs'):
        if f.name != 'main.rs': base.write(OUT / 'src' / f.name, base.patch(f.name, {'soc.rs': SOC, 'machine.rs': MACHINE}.get(f.name, [])))
    base.write(OUT / 'Cargo.toml', (BASE / 'emulator/crate/Cargo.toml').read_text().replace('../../vendor', str(BASE / 'vendor')))
    for n in ('Cargo.lock', 'build.rs'): base.write(OUT / n, (BASE / 'emulator/crate' / n).read_text())
    base.write(OUT / 'src/bin/reset.rs', (HERE / 'reset.rs').read_text())


if __name__ == '__main__': main()
