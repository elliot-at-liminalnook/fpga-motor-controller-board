"""Count executed instructions of an image in the Unicorn emulator (Arch package unicorn 2.1.4-2, hash checked).
This is a different emulator from the moteus one, so the M4 count is also a cross-check. SPDX-License-Identifier: MIT

    python3 -B studies/multiaxis/count.py fetch      (from independent/commercial; once, a small download into data/raw/multiaxis, nothing is installed)"""
import ctypes as C, hashlib, pathlib, re, struct, subprocess as sp, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'unicorn-2.1.4-2-x86_64.pkg.tar.zst'; URL = 'https://archive.archlinux.org/packages/u/unicorn/' + NAME
OURS = ROOT / 'data/raw/multiaxis' / NAME          # git ignores both folders; the second exists only on the owner's computer
PKG = next((p for p in (OURS, ROOT.parents[1] / 'revc/out/architecture-pkg' / NAME) if p.exists()), OURS)
SHA = '180f27f750034545e158191ff28c19ff56dc56fc803cbe2b40b7abd91b2283d3'

def missing():
    """What counting still needs, in words, or None."""
    d = ROOT / 'build/multiaxis/unicorn'
    return None if PKG.exists() or all((d / f).exists() for f in ('libunicorn.so.2', 'arm.h')) else 'the second emulator is not fetched: python3 -B studies/multiaxis/count.py fetch'

def fetch():
    """The distribution's own archive, by its fixed name. A file with another hash is not kept."""
    if OURS.exists() and hashlib.sha256(OURS.read_bytes()).hexdigest() == SHA: return OURS
    b = sp.run(['curl', '-fsSL', '-A', 'fetch/1.0', URL], check=True, capture_output=True).stdout
    if hashlib.sha256(b).hexdigest() != SHA: raise SystemExit('hash differs from the recorded one, so the file was not kept')
    OURS.parent.mkdir(parents=True, exist_ok=True); OURS.write_bytes(b); return OURS

def library():
    d = ROOT / 'build/multiaxis/unicorn'; d.mkdir(parents=True, exist_ok=True); so = d / 'libunicorn.so.2'
    if not so.exists() or not (d / 'arm.h').exists():
        assert hashlib.sha256(PKG.read_bytes()).hexdigest() == SHA
        for f in ('usr/lib/libunicorn.so.2', 'usr/include/unicorn/arm.h'):
            (d / f.split('/')[-1]).write_bytes(sp.run(['bsdtar', '-xOf', str(PKG), f], check=True, capture_output=True).stdout)

    text = re.sub(r'//.*|/\*.*?\*/', '', (d / 'arm.h').read_text())
    cpu = [t.split('=')[0].strip() for t in text.split('typedef enum uc_cpu_arm {')[1].split('}')[0].split(',') if t.strip()]
    reg = [t.split('=')[0].strip() for t in text.split('typedef enum uc_arm_reg {')[1].split('}')[0].split(',') if t.strip()]
    return C.CDLL(str(so)), cpu, reg

def run(image, at, mark, core):
    uc, cpus, regs = library(); h = C.c_void_p()
    model = cpus.index('UC_CPU_ARM_CORTEX_' + core.upper()); r0, sp_ = regs.index('UC_ARM_REG_R0'), regs.index('UC_ARM_REG_SP')
    def ok(e):
        if e: uc.uc_strerror.restype = C.c_char_p; raise RuntimeError(uc.uc_strerror(e))
    ok(uc.uc_open(1, 16 | 32, C.byref(h)))
    ok(uc.uc_ctl(h, C.c_uint32(7 | 1 << 26 | 1 << 30), C.c_int(model)))
    U = C.c_uint64
    for base, size in ((at & ~0xffff, 0x40000), (0x20000000, 0x20000), (0xE000E000, 0x1000)): ok(uc.uc_mem_map(h, U(base), U(size), 7))
    ok(uc.uc_mem_write(h, U(at), image, U(len(image))))
    v = C.c_uint32(0x20014000); ok(uc.uc_reg_write(h, sp_, C.byref(v)))
    marks, count = [], [0]; mark &= ~1; box = C.c_uint32()
    def hook(_, addr, size, user):
        if addr == mark:
            uc.uc_reg_read(h, r0, C.byref(box)); marks.append((box.value, count[0], count[0]))
            if box.value == 999: uc.uc_emu_stop(h)
        count[0] += 1
    fn = C.CFUNCTYPE(None, C.c_void_p, C.c_uint64, C.c_uint32, C.c_void_p)(hook); hh = C.c_void_p()
    ok(uc.uc_hook_add(h, C.byref(hh), 4, fn, None, U(1), U(0)))
    ok(uc.uc_emu_start(h, U(at | 1), U(0xffffffff), U(0), C.c_size_t(0)))
    buf = C.create_string_buffer(1024); ok(uc.uc_mem_read(h, U(0x20000000), buf, U(1024))); uc.uc_close(h)
    return marks, dict(enumerate(struct.unpack('<256I', buf.raw)))

if __name__ == '__main__':
    if sys.argv[1:] != ['fetch']: raise SystemExit(__doc__)
    print(fetch())
