"""Our changes to the bench of studies/guard, as exact replacements on hashed copies, and the build. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.prepare        from the repository root

guard.c (the card) and drivecheck.c (the checks in the drive) are compiled UNCHANGED. Only the simulated plant around them, the planted faults,
the limits handed to them and the note-taking differ. A replacement that does not match exactly once stops the build.
"""
import hashlib, os, shutil, subprocess as sp, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/guardpack'; SNAP = HERE / 'snap'
JOINT = [
    # one to nine wrong readings, and a reading that flips to and fro
    ('double jump = 0; uint32_t word = 0; Rng r;', 'double jump = 0; int bad = 0; double badv = 0; int flick = 0; long nread = 0; double flickv = 0; uint32_t word = 0; Rng r;'),
    ('s = b + jump + noise * n;', 's = b + jump + (bad > 0 ? (--bad, badv) : 0.) + (flick && (nread++ / flick) % 2 == 0 ? flickv : 0.) + noise * n;'),
    # a motor whose inductance differs between its two directions, and magnets that weaken when warm
    ('m.Ld = m.Lq = j.num("l_h", m.Ld);', 'm.Lq = j.num("l_h", m.Ld); m.Ld = j.num("ld_h", m.Lq); m.tc_m = j.num("tc_m", 0); warm_k = j.num("warm_k", 0); board_k = j.num("board_k", 0);'),
    ('g.l_h = P.m.Ld * (1 + jc.num("l_err", 0));', 'g.l_h = P.m.Lq * (1 + jc.num("l_err", 0));'),
    # set-up is done cold (25 C); the run starts warm
    ('P.init(P.bus.vs); int rc = api->init(&b, &g);', 'P.init(P.bus.vs); P.Tw = 25 + warm_k; P.Tc = 25 + .6 * warm_k; P.Th = 25 + board_k; for (double &z : P.Tf) z = P.Th; P.heat_params(); int rc = api->init(&b, &g);'),
    # limits: volts plus a share of the speed, set anew each step as studies/falsestop/winding.c does; and watchers that only take notes
    ('  dc D{}; bool checks = false;', '  struct Note { dc d{}; double emf = 1e9, fast = 0, t = -1; }; Note nt[5]; double warm_k = 0, board_k = 0, emf0 = 0, emf_fast = 0, own_t = -1, volts_t = -1, d_t = -1; bool dry = false; int own_code = 0;\n  dc D{}; bool checks = false;'),
    ('own_shorts = c.num("check_own_shorts", 0) > 0;', 'own_shorts = c.num("check_own_shorts", 0) > 0; emf0 = ck_emf; emf_fast = c.num("check_emf_fast", 0); dry = c.num("check_dry", 0) > 0; const double old_emf = c.num("old_emf", 150), old_sum = c.num("old_sum_a", 1e9);'),
    ('d.sum_n = 10; dc_init(&D, &d); }', 'd.sum_n = 10; dc_init(&D, &d);\n      for (int k = 0; k < 5; ++k) { dc_cfg e = d; if (k != 0) e.jump_n = 1 << 30; e.emf_lim = 1e9f; e.sum_lim = 1e9f; nt[k].emf = k == 1 ? ck_emf : k == 2 ? old_emf : 1e9; nt[k].fast = k == 1 ? emf_fast : 0; if (k == 3) e.sum_lim = (float)ck_sum; if (k == 4) e.sum_lim = (float)old_sum; dc_init(&nt[k].d, &e); } }'),
    ('vhigh = vb > volts_lim ? vhigh + 1 : 0; if (vhigh >= 5) D.fault = DC_VOLTS;', 'for (auto &z : nt) if (z.t < 0) { z.d.c.emf_lim = (float)(z.emf + z.fast * g.pole_pairs * std::fabs(z.d.w)); if (dc_step(&z.d, (float)(obs.enc * TAU / enc.cpr), (float)g.enc_elec_offset_rad, i_, v_)) z.t = t; }\n      D.c.emf_lim = (float)(emf0 + emf_fast * g.pole_pairs * std::fabs(D.w)); vhigh = vb > volts_lim ? vhigh + 1 : 0; if (vhigh >= 5) { if (volts_t < 0) volts_t = t; if (!dry) D.fault = DC_VOLTS; }'),
    ('if (D.fault || dc_step(&D, (float)(obs.enc * TAU / enc.cpr), (float)g.enc_elec_offset_rad, i_, v_)) {', 'if ((D.fault || dc_step(&D, (float)(obs.enc * TAU / enc.cpr), (float)g.enc_elec_offset_rad, i_, v_)) && d_t < 0) d_t = t; if (D.fault && !dry) {'),
    ('bm_out x{}; api->step(&obs, &x);', 'bm_out x{}; api->step(&obs, &x); if (own_t < 0 && dvon) { bm_tele z{}; api->telemetry(&z); const int f = kind == "reve" ? z.fault >> 16 : z.fault; if (f) own_t = t, own_code = kind == "reve" ? z.fault : f; }'),
]
ARM = [
    ('gc.coast_s = .02f;', 'gc.coast_s = (float)u.num("coast_s", .02);'),
    # one extra copy of the card per rule, each with that rule alone. They only take notes
    ('gd_init(&G, &gc);', 'gd_init(&G, &gc); gd GS[GD_NWHY]; double gs_t[GD_NWHY]; int gs_j[GD_NWHY]; for (int r = 0; r < GD_NWHY; ++r) { gd_cfg z = gc; z.rules = GD_BIT(r); z.track_n = z.fast_n = 2; gd_init(&GS[r], &z); gs_t[r] = -1; gs_j[r] = -1; }'),
    ('gd_step(&G, &gi, &go);', 'gd_step(&G, &gi, &go); for (int r = 1; r < GD_NWHY; ++r) if (gs_t[r] < 0) { gd_out z{}; gd_step(&GS[r], &gi, &z); if (GS[r].state) gs_t[r] = t, gs_j[r] = GS[r].joint; }'),
    ('else if (f.type == "own_freeze")', '''else if (f.type == "enc_bad") { x.enc.bad = (int)f.n; x.enc.badv = f.v; } else if (f.type == "enc_flick") { x.enc.flick = (int)f.n; x.enc.flickv = f.v; x.enc.nread = 0; }
        else if (f.type == "phase_stuck") x.stuck[0] = x.obs.adc_i[0]; else if (f.type == "phase_gain") x.ge[0] = (1 + x.ge[0]) * f.v - 1; else if (f.type == "phase_offset") x.off[0] += f.v; else if (f.type == "resistance") x.P.m.R *= f.v; else if (f.type == "magnet") x.P.m.flux *= f.v; else if (f.type == "open_phase") x.P.cut[0] = true;
        else if (f.type == "own_freeze")'''),
    ('struct F { std::string type; int j; double t, ang, v;', 'struct F { std::string type; int j; double t, ang, v, n;'),
    ('x.num("value", 0)});', 'x.num("value", 0), x.num("n", 0)});'),
    ('x.P.th / x.N(), x.P.vt}; std::fwrite(r2, 8, 8, tf);', 'x.P.th / x.N(), x.P.vt, 1.5 * x.P.m.pp * (x.P.lam * x.P.y[1] + (x.P.m.Ld - x.P.m.Lq) * x.P.y[0] * x.P.y[1]), x.P.y[0]}; std::fwrite(r2, 8, 10, tf);'),
    ('vec("m_law",', 'if (guard) { o << ",\\"rule_t\\":["; for (int r = 1; r < GD_NWHY; ++r) { o << (r > 1 ? "," : ""); if (gs_t[r] < 0) o << "null"; else o << gs_t[r]; } o << "]"; } const char *NN[5] = {"note_jump", "note_emf", "note_emf_old", "note_sum", "note_sum_old"}; for (int k = 0; k < 5; ++k) vec(NN[k], [&](int i) { return js[i]->nt[k].t < 0 ? NAN : js[i]->nt[k].t; }); vec("note_volts", [&](int i) { return js[i]->volts_t < 0 ? NAN : js[i]->volts_t; }); vec("own_t", [&](int i) { return js[i]->own_t < 0 ? NAN : js[i]->own_t; }); vec("own_code", [&](int i) { return (double)js[i]->own_code; }); vec("old_share", [&](int i) { return (double)js[i]->nt[2].d.top_share; });\n  vec("m_law",'),
]


SOFT = [('i[k] > 1 ? 1 : i[k] < -1 ? -1 : i[k]', 'i[k] > soft() ? 1 : i[k] < -soft() ? -1 : i[k] / soft()'), ('#define TURN 6.2831853f', '#include <stdlib.h>\n#define TURN 6.2831853f\nstatic float soft(void) { static float s; if (s == 0) { const char *e = getenv("DC_SOFT"); s = e ? (float)atof(e) : 1; } return s; }')]
# SOFT builds arm_soft, the only program with a changed check: the dead-time correction fades in over DC_SOFT amps instead of 1 A


def swap(text, changes, name):
    for a, b in changes:
        a2 = a if text.count(a) == 1 else None
        if a2 is None: raise RuntimeError(f'{name}: {text.count(a)} matches for {a[:70]!r}')
        text = text.replace(a, b)
    return text


def check():
    for l in (SNAP / 'SHA256SUMS').read_text().splitlines():
        h, f = l.split()
        if hashlib.sha256((SNAP / f).read_bytes()).hexdigest() != h: raise RuntimeError('changed copy: ' + f)


def build():
    from independent.commercial.studies.guardpack import counting
    check(); WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        d = Path(d); shutil.copytree(SNAP / 'guard', d / 'studies/guard'); s = d / 'studies/guard'; (d / 'bench').symlink_to(TOP / 'bench')
        (s / 'joint.hpp').write_text(swap((s / 'joint.hpp').read_text(), JOINT, 'joint.hpp')); (s / 'arm.cpp').write_text(swap((s / 'arm.cpp').read_text(), ARM, 'arm.cpp'))
        for f in ('guard', 'drivecheck', 'snap/watcher'): sp.run(['gcc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-fPIC', '-c', f'{f}.c', '-o', Path(f).name + '.o'], cwd=s, check=True); sp.run(['gcc', '-std=c99', '-O3', '-march=native', '-flto', '-c', f'{f}.c', '-o', Path(f).name + '.fast.o'], cwd=s, check=True)
        sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wno-stringop-overflow', 'arm.cpp', 'guard.o', 'drivecheck.o', 'watcher.o', '-o', 'arm', '-ldl'], cwd=s, check=True); os.replace(s / 'arm', WORK / 'arm')
        (s / 'soft.c').write_text(swap((s / 'drivecheck.c').read_text(), SOFT, 'drivecheck.c')); sp.run(['gcc', '-std=c99', '-O2', '-fPIC', '-c', 'soft.c', '-o', 'soft.o'], cwd=s, check=True); sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wno-stringop-overflow', 'arm.cpp', 'guard.o', 'soft.o', 'watcher.o', '-o', 'arm_soft', '-ldl'], cwd=s, check=True); os.replace(s / 'arm_soft', WORK / 'arm_soft')
        (s / 'hours.cpp').write_text(swap((SNAP / 'duty.cpp').read_text(), counting.CHANGES, 'duty.cpp').replace('snap/guard/snap/', 'snap/').replace('snap/guard/', ''))
        sp.run(['g++', '-std=c++17', '-DJOINTS=3', '-O3', '-march=native', '-flto=1', '-ffast-math', '-fno-finite-math-only', 'hours.cpp', 'guard.fast.o', 'drivecheck.fast.o', 'watcher.fast.o', '-lm', '-o', 'hours'], cwd=s, check=True); os.replace(s / 'hours', WORK / 'hours')
    print('built', WORK)


if __name__ == '__main__': build()
