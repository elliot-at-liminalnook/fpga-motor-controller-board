"""Turns the raw downloads into small arrays in build/reality/. SPDX-License-Identifier: MIT
  python3 -B -m independent.commercial.studies.reality.raw anymal MISSION | ur5
No downloaded code is run. The blosc-1/lz4 container is unpacked here by hand; the lz4 blocks go through the system's liblz4."""
import ctypes, json, re, struct, sys, tarfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; RAW = ROOT / "data/raw/reality"; OUT = ROOT / "build/reality"
JOINTS = [f"{a}_{b}" for a in ("LF", "RF", "LH", "RH") for b in ("HAA", "HFE", "KFE")]          # order: the record's own .zattrs
KEYS = dict(i="state_current", T="state_joint_torque", q="state_joint_position", G="state_gear_position", v="state_joint_velocity", V="state_gear_velocity", qc="command_position", vc="command_velocity", tc="command_joint_torque", kp="command_pid_gains_p", kd="command_pid_gains_d", mode="command_mode")
UR = dict(q_ask=1, q=7, v_ask=13, v=19, i_ask=25, i=31, a_ask=37, T_ask=43, i_ctl=49, tool=55, force=61, temp=67)      # first column, from UR5TestResult_header.xlsx


def blosc(b):
    """Blosc 1 frame: 16-byte header, block offsets, then per block one lz4 piece per byte of the type (or one piece)."""
    _, _, flag, size, n, block, _ = struct.unpack("<BBBBiii", b[:16])
    if flag & 2: return b[16:16 + n]
    if flag >> 5 != 1: raise ValueError("not lz4")
    count = -(-n // block); lz = ctypes.CDLL("liblz4.so.1").LZ4_decompress_safe; out = []
    for k, p in enumerate(struct.unpack(f"<{count}i", b[16:16 + 4 * count])):
        m = min(block, n - k * block); parts = 1 if flag & 16 or m != block else size; piece = m // parts; raw = []
        for _ in range(parts):
            c, = struct.unpack("<i", b[p:p + 4]); p += 4; d = b[p:p + c]; p += c
            if c != piece:
                o = ctypes.create_string_buffer(piece)
                if lz(d, o, c, piece) != piece: raise ValueError("damaged lz4 block")
                d = o.raw
            raw.append(d)
        raw = b"".join(raw)
        if flag & 1 and size > 1: raw = np.frombuffer(raw[:m // size * size], np.uint8).reshape(size, -1).T.tobytes() + raw[m // size * size:]
        out.append(raw)
    return b"".join(out)


def anymal(mission):
    """One mission -> arrays [sample, joint] at 400 Hz."""
    meta, data = {}, {}; want = {f"{j:02d}_{k}": (s, j) for s, k in KEYS.items() for j in range(12)}; want["timestamp"] = ("t", 0)
    with tarfile.open(RAW / "grandtour" / mission / "act.tar") as t:
        for m in t:
            p = m.name.split("/")
            if len(p) != 3 or p[1] not in want or not m.isfile(): continue
            b = t.extractfile(m).read()
            if p[2] == ".zarray": meta[p[1]] = json.loads(b)
            elif p[2][0] != ".": data.setdefault(p[1], {})[int(p[2].split(".")[0])] = b
    arr = {k: np.concatenate([np.frombuffer(blosc(c), meta[k]["dtype"]) for _, c in sorted(v.items())])[:meta[k]["shape"][0]].astype(float) for k, v in data.items()}
    if set(arr) != set(want): raise ValueError(f"missing channels: {sorted(set(want) - set(arr))}")
    t = arr["timestamp"]; out = {s: np.stack([arr[f"{j:02d}_{k}"] for j in range(12)], 1) for s, k in KEYS.items()}; OUT.mkdir(parents=True, exist_ok=True); np.savez(OUT / f"anymal-{mission}.npz", t=t - t[0], **out); return len(t), t[-1] - t[0]


def ur5():
    """18 runs -> arrays [sample, 73]. Rows are printed Python tuples, not real CSV."""
    out = {}
    for f in sorted((RAW / "nist").glob("ur5testresult*csv*")):
        rows = [[float(x) for x in re.findall(r"-?\d+\.?\d*(?:e[-+]?\d+)?", l)] for l in f.read_text().splitlines() if l.strip()]; bad = [k for k, r in enumerate(rows) if len(r) != 73]
        if bad: raise ValueError(f"{f.name}: odd rows {bad[:5]}")
        out[re.sub("ur5testresult|payload|csv|-0$", "", f.name).replace("csv", "")] = np.array(rows)
    OUT.mkdir(parents=True, exist_ok=True); np.savez(OUT / "ur5.npz", **out); return {k: v.shape for k, v in out.items()}


if __name__ == "__main__": print(anymal(sys.argv[2]) if sys.argv[1] == "anymal" else ur5())
