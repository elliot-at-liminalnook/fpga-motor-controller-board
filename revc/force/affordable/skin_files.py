"""Read only the pinned indentation tables from Kirk Haskell's CC BY 4.0 data."""
import argparse
import csv
import hashlib
import re
import time
from urllib.parse import urljoin, urlsplit

from . import HERE, OUT
from .public import client
from .learn import check

REVISION="4eb9025bee6499a2250af8541038adb2b74da5c4"
BASE="https://huggingface.co/datasets/KirkHaskell/magnetic-skin-presses/"
FOLDER=OUT/"public/skin"
LOCK=HERE/"skin_files.csv"


def retrieve(s,path,size,large):
    url=BASE+("resolve/" if large else "raw/")+REVISION+"/"+path
    for _ in range(5):
        target=urlsplit(url)
        check(target.scheme=="https" and (target.hostname=="huggingface.co"
              or target.hostname.endswith(".cdn.hf.co") or target.hostname=="cas-bridge.xethub.hf.co"),
              "unexpected remote host")
        with s.get(url,timeout=(10,50),allow_redirects=False,stream=True) as r:
            if r.is_redirect:
                url=urljoin(url,r.headers["Location"])
                continue
            if r.status_code!=200:
                raise IOError("failed to read "+path+" HTTP "+str(r.status_code))
            return r.raw.read(size+1,decode_content=True)
    raise IOError("too many redirects for "+path)


def file(session,path,size,object_id,sha):
    check(re.fullmatch(r"(?:collect/[0-9]{8}_[0-9]{6}/steps\.csv|skins\.json|runs\.csv)",path)
          and 0<size<50_000_000 and re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}",object_id),
          "unexpected input")
    dest=FOLDER/path
    if dest.exists():
        raw=dest.read_bytes()
    elif session is None:
        raise FileNotFoundError("run python3 -B -m revc.force.affordable.skin_files --fetch")
    else:
        raw=retrieve(session,path,size,len(object_id)==64)
        time.sleep(.2)
    check(len(raw)==size,"size mismatch "+path)
    digest=hashlib.sha256(raw).hexdigest()
    upstream=hashlib.sha1(b"blob %d\0"%len(raw)+raw).hexdigest() if len(object_id)==40 else digest
    check(upstream==object_id and (not sha or digest==sha),"content mismatch "+path)
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        staging=dest.with_suffix(".part")
        staging.write_bytes(raw)
        staging.replace(dest)
    return digest


def verify(fetch=False):
    with LOCK.open() as fp:
        rows=list(csv.DictReader(fp))
    check(len(rows)==len({r["path"] for r in rows})==62,"table count")
    with client() as s:
        for r in rows:
            check(len(r["sha256"])==64,"missing digest")
            file(s if fetch else None,r["path"],int(r["bytes"]),r["object_id"],r["sha256"])
    print("Verified 60 indentation files and 2 registry files")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch",action="store_true")
    verify(p.parse_args().fetch)
