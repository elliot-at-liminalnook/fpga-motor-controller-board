//! Compile the vendor's motor model (motor_sim.cc) with the host compiler.
use std::process::Command;
fn main() {
    let vendor = std::env::var("MOTEUS_VENDOR").expect("MOTEUS_VENDOR");
    let out = std::env::var("OUT_DIR").unwrap();
    let source = format!("{vendor}/fw/emulator/motor_sim.cc");
    let object = format!("{out}/motor_sim.o");
    let library = format!("{out}/libmotor_sim.a");
    let run = |program: &str, args: &[&str]| {
        assert!(Command::new(program).args(args).status().unwrap().success());
    };
    run("g++", &["-std=c++20", "-O2", "-fPIC", "-I", &vendor, "-c", &source, "-o", &object]);
    run("ar", &["crs", &library, &object]);
    println!("cargo:rustc-link-search=native={out}");
    println!("cargo:rustc-link-lib=static=motor_sim");
    println!("cargo:rustc-link-lib=stdc++");
    println!("cargo:rerun-if-changed={source}");
}
