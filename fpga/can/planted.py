#!/usr/bin/env python3
"""Shows that the simulation checks in check.py can fail: breaks a copy of can_fd.v in one small way at a time and
expects check.py to print FAIL on the line that fault is meant to trip. Takes about three minutes.

Given --reference PATH (the recorded frames reference_check.py uses), it plants two more faults for that check.

Not covered: the build checks (size and speed) have no fault planted for them.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# (name, text to find, text to put instead, words that must appear on a FAIL line)
FAULTS = [
    ("crc17_polynomial", "POLY17 = 17'h1685B", "POLY17 = 17'h1685A", "bit for bit"),
    ("crc21_polynomial", "POLY21 = 21'h102899", "POLY21 = 21'h102898", "bit for bit"),
    ("stuff_count_not_gray", "wire [2:0]  gray = stuff_cnt ^ (stuff_cnt >> 1);", "wire [2:0]  gray = stuff_cnt;", "bit for bit"),
    ("stuff_after_six", "stuff_now <= (new_same == 3'd5);", "stuff_now <= (new_same == 3'd6);", "bit for bit"),
    ("fixed_stuff_same", "CRCF:    wb = (q == 0) ? ~last :", "CRCF:    wb = (q == 0) ? last :", "ran to its end"),
    ("length_table", "4'd13: dlc2len = 7'd32;", "4'd13: dlc2len = 7'd24;", "sigrok's CAN decoder"),
    ("identifier_bit", "wire [20:0] hdr_tx = {p_id, 1'b0,", "wire [20:0] hdr_tx = {p_id ^ 11'h004, 1'b0,", "sigrok's CAN decoder"),
    ("received_bit_order", "rx_wdata <= {rbyte[6:0], b};", "rx_wdata <= {b, rbyte[6:0]};", "second controller"),
    ("no_acknowledge", "ACK:             can_tx <= (txing || crc_err) ? 1'b1 : 1'b0;", "ACK:             can_tx <= 1'b1;", "ran to its end"),
    ("arbitration_ignored", "if (n <= 6'd11 && can_tx) txing <= 1'b0;", "if (1'b0) txing <= 1'b0;", "both ask at once"),
    ("sender_error_adds_1", "tec <= tec + 9'd8;", "tec <= tec + 9'd1;", "error counters after that"),
    ("missing_ack_accepted", "ACK:  begin if (txing && b) begin e = 1'b1; e_ack = 1'b1; end else st <= ADEL; end", "ACK:  st <= ADEL;", "alone on the bus"),
    ("alone_goes_bus_off", "if (!(passive && e_ack_r) && !busoff) tec", "if (!busoff) tec", "alone on the bus"),
    ("receiver_ignores_errors", "e_r <= e; e_tx <= txing; e_ack_r <= e_ack;", "e_r <= e && txing; e_tx <= txing; e_ack_r <= e_ack;", "forced dominant"),
]
only = [a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".vhd")] or None
bad = 0
for name, find, put, words in FAULTS:
    if only and name not in only:
        continue
    text = open(os.path.join(HERE, "can_fd.v")).read()
    if find not in text:
        print(f"  FAIL  {name}: the text to break is not in can_fd.v any more"); bad += 1; continue
    tmp = tempfile.mkdtemp(prefix="fpga_can_planted_")
    rtl = os.path.join(tmp, "can_fd.v")
    open(rtl, "w").write(text.replace(find, put))
    run = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--rtl", rtl, "--skip-build"], capture_output=True, text=True)
    good = run.returncode != 0 and any("FAIL" in x and words in x for x in run.stdout.splitlines())
    bad += not good
    print(f"  {'PASS' if good else 'FAIL'}  planted {name}: check.py {'failed on' if good else 'did NOT fail on'} \"{words}\"")
    if not good:
        print("\n".join("          " + x[:150] for x in (run.stdout + run.stderr).splitlines() if "FAIL" in x or "rror" in x)[:1500])
# With the recorded reference frames to hand (see reference_check.py for where they come from), two more: faults
# that our own two-controller test cannot see, because both of its controllers would share them.
if "--reference" in sys.argv:
    data_set = sys.argv[sys.argv.index("--reference") + 1]
    REF_FAULTS = [
        ("early_edge_counted_out", "if (bd || tq >= early_lim) begin tq <= SYNC + 1; bd_r <= 1'b1; after_smp <= 1'b0; end", "if (bd || tq >= early_lim) tq <= bt_last;", "frames accepted"),
        ("crc_starts_at_zero", "crc17 <= POLY17; crc21 <= POLY21;", "crc17 <= 17'd0; crc21 <= 21'd0;", "frames accepted"),
    ]
    for name, find, put, words in REF_FAULTS:
        text = open(os.path.join(HERE, "can_fd.v")).read()
        if find not in text:
            print(f"  FAIL  {name}: the text to break is not in can_fd.v any more"); bad += 1; continue
        tmp = tempfile.mkdtemp(prefix="fpga_can_planted_")
        rtl = os.path.join(tmp, "can_fd.v")
        open(rtl, "w").write(text.replace(find, put))
        run = subprocess.run([sys.executable, os.path.join(HERE, "reference_check.py"), data_set, "--rtl", rtl], capture_output=True, text=True)
        good = run.returncode != 0 and any("FAIL" in x and words in x for x in run.stdout.splitlines())
        own = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--rtl", rtl, "--skip-build"], capture_output=True, text=True)
        bad += not good
        print(f"  {'PASS' if good else 'FAIL'}  planted {name}: reference_check.py {'failed on' if good else 'did NOT fail on'} \"{words}\" "
              f"(our own check.py {'also fails' if own.returncode else 'passes: it cannot see this fault'})")
print("Every planted fault was caught." if not bad else f"{bad} PLANTED FAULTS WERE NOT CAUGHT.")
sys.exit(1 if bad else 0)
