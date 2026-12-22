// The end of the timing program: ../../studies/faultwire's bench, made by its prepare.py, with our settings. SPDX-License-Identifier: Apache-2.0
//   timing ELF BOARD PWM_HZ [NAME=VALUE ...]     one line of JSON for each thing the drive can be doing
fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let mut b = Bench::new(&a[0], Board::from_name(&a[1]).ok_or("unknown board")?, a[2].parse().map_err(|e| format!("{e}"))?)?;
    for s in &a[3..] { let (k, v) = s.split_once('=').ok_or("NAME=VALUE")?; b.conf(k, v)?; }
    b.isrs(100)?;
    b.timing()
}
