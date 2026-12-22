//! multiaxis_run IMAGE.bin ADDRESS MARK_ADDRESS [wait_states]: prints "mark cycle instruction" and the results.
//! SPDX-License-Identifier: Apache-2.0
use moteus_emulator::{Board, Machine};
use zmu_cortex_m::bus::Bus;
use zmu_cortex_m::core::register::BaseReg;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let hex = |s: &str| u32::from_str_radix(s.trim_start_matches("0x"), 16).unwrap();
    let (at, mark) = (hex(&a[2]), hex(&a[3]) & !1);
    let image = std::fs::read(&a[1]).unwrap();
    let mut m = if at < 0x0900_0000 && at >= 0x0800_0000 {
        let mut m = Machine::with_flash_image(&image, Board::R5).unwrap(); // starts from the vector table
        m.cpu.running = true;
        m
    } else {
        Machine::with_ram_program(&image, at, Board::R5).unwrap()
    };
    loop {
        let pc = m.cpu.get_pc();
        if pc == mark {
            let id = m.cpu.r0_12[0];
            println!("M {} {} {}", id, m.cpu.cycle_count, m.cpu.instruction_count);
            if id == 999 { break; }
        }
        if m.cpu.instruction_count > 50_000_000 { panic!("did not finish, pc {pc:#x}"); }
        m.step().unwrap();
    }
    for k in 0..256u32 { println!("R {} {}", k, m.cpu.read32(0x2000_0000 + 4 * k).unwrap()); }
}
