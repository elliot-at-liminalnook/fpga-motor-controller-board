"""Luciw, Jarocka and Edin 2014, WAY-EEG-GAL, CC0.

Select the public lift summaries from Figshare collection
10.6084/m9.figshare.c.988376.v2. Byte ranges avoid unrelated recordings.
Verify both the original ZIP member CRC and a locally pinned SHA-256.
This repository contains measurements derived from selected variables,
no copied recordings or upstream programs.
"""
import csv
import hashlib
import io
import subprocess
import zlib

import numpy as np
from scipy.io import loadmat

from ..held import need
from . import EVIDENCE, ROOT

LOCATION=ROOT/"docs/datasheets/revc/force"
NAMES="""Part Run Lift CurW CurS PrevW PrevS StartTime LEDOn LEDOff BlockType
tIndTouch tThumbTouch tFirstDigitTouch tBothDigitTouch tIndStartLoadPhase
tThuStartLoadPhase tBothStartLoadPhase tLiftOff tReplace tIndRelease tThuRelease
tBothReleased GF_Max LF_Max dGF_Max dLF_Max tGF_Max tLF_Max tdGF_Max tdLF_Max
GF_Hold LF_Hold tHandStart tHandStop tPeakVelHandReach tPeakVelHandRetract
GripAparture_Max tGripAparture_Max Dur_Reach Dur_Preload Dur_LoadPhase Dur_Release""".split()


def verified(data,r):
    need(len(data)==int(r["bytes"]) and hashlib.sha256(data).hexdigest()==r["sha256"]
         and f"{zlib.crc32(data):08x}"==r["crc32"],"WAY member changed")
    return data


def unpack(payload,r):
    need(len(payload)==int(r["compressed"]) and int(r["method"])==8,"WAY range")
    dec=zlib.decompressobj(-15)
    decoded=dec.decompress(payload,int(r["bytes"])+1)
    need(dec.eof and not dec.unused_data,"WAY stream truncated or oversized")
    return verified(decoded,r)


def retrieve(r):
    origin=f'https://ndownloader.figshare.com/files/{int(r["file_id"])}'
    start,size=int(r["start"]),int(r["compressed"])
    need(0<start<start+size<=int(r["source_bytes"]) and
         max(size,int(r["bytes"]))<10_000_000,"WAY input bounds")
    cmd=["curl","-q","--proto","=https","--proto-redir","=https","-fsSL",
         "--max-redirs","5","--connect-timeout","15","--max-time","180",
         "--retry","2","--retry-all-errors","--max-filesize",str(size),
         "--range",f"{start}-{start+size-1}",origin]
    return unpack(subprocess.run(cmd,check=True,capture_output=True).stdout,r)


def records(fetch=False,folder=LOCATION):
    table="way_inputs.csv"
    rows=list(csv.DictReader((EVIDENCE/table).read_text().splitlines()))
    need([int(r["dataset"]) for r in rows]==list(range(1,13)),"12 WAY archives")
    for i,r in enumerate(rows,1):
        name=f"P{i}_AllLifts.mat"
        path=folder/name
        need(name==r["path"] and not path.is_symlink(),"WAY file name")
        if not path.exists() and fetch:
            data=retrieve(r)
            folder.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
        need(path.is_file() and path.stat().st_size==int(r["bytes"]),
             f"missing {name}. Use --fetch once")
        yield i,verified(path.read_bytes(),r)


def lifts(fetch=False):
    tables=[]
    for participant,record in records(fetch=fetch):
        block=loadmat(io.BytesIO(record),variable_names=["P"],simplify_cells=True)["P"]
        values=block["AllLifts"]
        need(list(block["ColNames"])==NAMES and values.shape==(294,43)
             and (values[:,0]==participant).all(),"unexpected WAY table")
        tables.append(values)
    data=np.concatenate(tables)
    return np.rec.fromarrays(data.T,names=NAMES)
